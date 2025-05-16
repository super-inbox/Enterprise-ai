import numpy as np
import cvxpy as cp
import re
import copy
import concurrent.futures
import random
import moviepy
from moviepy.editor import (
    VideoFileClip,
    CompositeVideoClip,
    CompositeAudioClip,
    AudioFileClip,
    concatenate_audioclips
)
from PIL import Image, ImageDraw, ImageFont
import subprocess
import json
import logging
import whisperx
import time
import os
import openai 
from openai import OpenAI 
import traceback
from TTS.api import TTS # Assuming TTS is installed (e.g., coqui_tts)
import torch
from pydub import AudioSegment
from pyannote.audio import Pipeline
import wave # For checking audio file validity

# Import the new config loader
from .config_loader import get_config_value, load_config # Ensure 'utils' is a package with __init__.py

logger = logging.getLogger(__name__)

# --- Global Configurations & Model Initializations ---
# These models are initialized once when the module is loaded (Function App warm start)
# and reused across multiple invocations.

# Logging configuration (can be moved to a central logging utility if desired)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Load configuration at module startup
try:
    load_config() # Pre-load and validate config
except Exception as e:
    logger.critical(f"Failed to load application configuration: {e}. AI functionalities might be severely limited.")
    # In a real application, you might want to gracefully shut down or disable functionality.
    # For a Function App, this might cause the function to fail on startup.
    # Depending on how critical the config is, you might exit or just log and continue with defaults.
    # For this example, we'll let it log and proceed, but errors will likely follow if critical configs are missing.

# OpenAI Client
OPENAI_API_KEY = get_config_value("api_keys.OPENAI_API_KEY")
openai_client = None
if OPENAI_API_KEY:
    try:
        openai_client = OpenAI(api_key=OPENAI_API_KEY)
        logger.info("OpenAI client initialized.")
    except Exception as e:
        logger.error(f"Error initializing OpenAI client: {e}")
else:
    logger.warning("OPENAI_API_KEY not found in environment variables or config.json. OpenAI TTS will not function.")

# Hugging Face API Key for Diarization
HF_API_KEY = get_config_value("api_keys.HF_API_KEY")
if not HF_API_KEY:
    logger.warning("HF_API_KEY not found in environment variables or config.json. Diarization may fail or be limited.")


# Determine device for AI models
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
logger.info(f"Using device: {DEVICE}")

# WhisperX (ASR & Alignment) Models
whisperx_model = None
whisperx_model_name = get_config_value("model_settings.whisperx_model_name", "large-v3") # From config.json
try:
    whisperx_model = whisperx.load_model(whisperx_model_name, device=DEVICE, compute_type="float32")
    logger.info(f"WhisperX ASR model '{whisperx_model_name}' loaded globally.")
except Exception as e:
    logger.error(f"Error loading WhisperX ASR model '{whisperx_model_name}' globally: {e}", exc_info=True)

# Pyannote (Diarization) Pipeline
diarize_model = None
try:
    # Ensure HF_API_KEY is available and valid for pyannote.audio
    if HF_API_KEY:
        diarize_model = Pipeline.from_pretrained(
            "pyannote/speaker-diarization-3.1",
            use_auth_token=HF_API_KEY
        ).to(torch.device(DEVICE))
        logger.info("Pyannote Diarization model loaded globally.")
    else:
        logger.warning("Pyannote Diarization model not loaded due to missing HF_API_KEY.")
except Exception as e:
    logger.error(f"Error loading Pyannote Diarization model globally: {e}", exc_info=True)

# Pyannote (Diarization) Pipeline
diarize_model = None
diarization_model_name = get_config_value("model_settings.diarization_model_name", "pyannote/speaker-diarization-3.1") # From config.json
try:
    if HF_API_KEY:
        diarize_model = Pipeline.from_pretrained(
            diarization_model_name,
            use_auth_token=HF_API_KEY
        ).to(torch.device(DEVICE))
        logger.info(f"Pyannote Diarization model '{diarization_model_name}' loaded globally.")
    else:
        logger.warning(f"Pyannote Diarization model '{diarization_model_name}' not loaded due to missing HF_API_KEY.")
except Exception as e:
    logger.error(f"Error loading Pyannote Diarization model '{diarization_model_name}' globally: {e}", exc_info=True)

# Coqui TTS (XTTS) Model
coqui_tts_model = None
coqui_tts_model_name = get_config_value("model_settings.tts_xtts_model_name", "tts_models/multilingual/multi-dataset/your_tts") # From config.json
try:
    os.environ["COQUI_TOS_AGREED"] = "1" # Accept license terms
    coqui_tts_model = TTS(model_name=coqui_tts_model_name, progress_bar=False)
    logger.info(f"Coqui XTTS model '{coqui_tts_model_name}' loaded globally.")
except Exception as e:
    logger.error(f"Error loading Coqui XTTS model '{coqui_tts_model_name}' globally: {e}", exc_info=True)
    coqui_tts_model = None # Ensure it's None if loading fails

# --- Helper Functions ---

def _run_demucs(audio_input_path: str, output_dir: str) -> str:
    """
    Runs Demucs to separate audio into stems.
    """
    try:
        # Ensure output directory exists for demucs
        os.makedirs(output_dir, exist_ok=True)
        subprocess.run([
            "demucs",
            "-n", "htdemucs",  # 4-stem model
            "-o", output_dir,  # Output directory
            audio_input_path
        ], check=True)
        logger.info(f"Demucs processing completed for {audio_input_path}. Output in {output_dir}")
        return os.path.join(output_dir, "htdemucs", os.path.splitext(os.path.basename(audio_input_path))[0])
    except FileNotFoundError:
        logger.error("Demucs command not found. Ensure Demucs is installed and in PATH.")
        raise RuntimeError("Demucs not found. Please install Demucs.")
    except subprocess.CalledProcessError as e:
        logger.error(f"Demucs failed for {audio_input_path}. Stderr: {e.stderr}", exc_info=True)
        raise RuntimeError(f"Demucs processing failed: {e.stderr}")
    except Exception as e:
        logger.error(f"Unexpected error during Demucs processing: {e}", exc_info=True)
        raise

def _extract_background_audio(audio_path: str, temp_dir: str) -> str:
    """
    Uses Demucs to separate audio and extract background (non-vocal) parts.
    Merges drums, bass, and other stems into a single background track.
    Returns the path to the extracted background audio.
    """
    separated_output_dir = os.path.join(temp_dir, "separated_stems")
    demucs_output_path = _run_demucs(audio_path, separated_output_dir)

    # Locate separated stem files
    drums_path = os.path.join(demucs_output_path, "drums.wav")
    bass_path = os.path.join(demucs_output_path, "bass.wav")
    other_path = os.path.join(demucs_output_path, "other.wav")
    vocals_path = os.path.join(demucs_output_path, "vocals.wav") # Vocals might be useful too

    background_audio_path = os.path.join(temp_dir, "background_segments.wav")

    try:
        # Check if stem files exist before loading
        if not all(os.path.exists(p) for p in [drums_path, bass_path, other_path]):
            logger.warning(f"One or more Demucs stem files missing. Attempting to proceed with available stems.")
            # Fallback if stems are missing (e.g. demucs failed partially)
            # This logic should be more robust in a real scenario
            background = AudioSegment.silent(duration=1) # Create a silent segment to start
            if os.path.exists(drums_path): background += AudioSegment.from_wav(drums_path)
            if os.path.exists(bass_path): background = background.overlay(AudioSegment.from_wav(bass_path))
            if os.path.exists(other_path): background = background.overlay(AudioSegment.from_wav(other_path))
        else:
            drums = AudioSegment.from_wav(drums_path)
            bass = AudioSegment.from_wav(bass_path)
            other = AudioSegment.from_wav(other_path)
            background = drums.overlay(bass).overlay(other)

        background.export(background_audio_path, format="wav")
        logger.info(f"Saved non-speech (background) audio to: {background_audio_path}")
        return background_audio_path
    except Exception as e:
        logger.error(f"Error merging background audio stems: {e}", exc_info=True)
        return None # Indicate failure to get background audio

def _extract_speaker_samples(result_segments: list, audio_clip: AudioFileClip, temp_dir: str) -> dict:
    """
    Extracts short audio samples for each detected speaker.
    Returns a dictionary mapping speaker ID to sample file path.
    """
    speaker_audio = {}
    for segment in result_segments:
        speaker = segment.get("speaker", "SPEAKER_00")
        if speaker not in speaker_audio:
            speaker_audio[speaker] = []
        speaker_audio[speaker].append((segment["start"], segment["end"]))

    speaker_sample_paths = {}
    for speaker, segments in speaker_audio.items():
        speaker_clips = [audio_clip.subclip(start, end) for start, end in segments]
        if not speaker_clips:
            continue
        
        try:
            combined_clip = concatenate_audioclips(speaker_clips)
            # Take up to 30 seconds as a sample, or the full clip if shorter
            truncated_clip = combined_clip.subclip(0, min(30, combined_clip.duration))
            sample_path = os.path.join(temp_dir, f"speaker_{speaker}_sample.wav")
            truncated_clip.write_audiofile(sample_path, logger=None) # Suppress moviepy internal logger
            speaker_sample_paths[speaker] = sample_path
            logger.info(f"Created sample for {speaker}: {sample_path}")
        except Exception as e:
            logger.warning(f"Could not create sample for {speaker}: {e}. Skipping.", exc_info=True)

    return speaker_sample_paths

# --- Core AI Functions ---

def transcribe_video_with_speakers(video_path: str, temp_dir: str) -> tuple[list, str, str, dict]:
    """
    Transcribes video, performs speaker diarization, and extracts background audio.
    Returns:
    - transcription_json (list): List of dicts with 'start', 'end', 'text', 'speaker'.
    - detected_language (str): Detected language code.
    - background_audio_path (str): Path to separated background audio file.
    - speaker_sample_paths (dict): Dict of speaker_id -> path to sample audio.
    """
    if not whisperx_model or not diarize_model:
        raise RuntimeError("WhisperX or Diarization models not loaded. Cannot transcribe.")

    # 1. Extract audio from video
    audio_path = os.path.join(temp_dir, "extracted_audio.wav")
    video_clip = None # Initialize to None for finally block
    audio_clip = None # Initialize to None for finally block

    try:
        video_clip = VideoFileClip(video_path)
        audio_clip = video_clip.audio
        audio_clip.write_audiofile(audio_path, logger=None) # Suppress moviepy internal logger
        logger.info(f"Audio extracted from video: {audio_path}")

        # 2. Extract background audio
        background_audio_path = _extract_background_audio(audio_path, temp_dir)
        
        # 3. Transcribe
        logger.info("Starting WhisperX transcription...")
        result = whisperx_model.transcribe(audio_path, chunk_size=6, print_progress=True)
        logger.info("Audio transcription completed.")
        detected_language = result["language"]
        logger.info(f"Detected language: {detected_language}")

        # # 4. Alignment
        # logger.info("Starting transcription alignment...")
        # if not whisperx_align_model_a or not whisperx_align_metadata:
        #      # Load align model if not loaded globally, or for different language
        #     model_a, metadata = whisperx.load_align_model(language_code=detected_language, device=DEVICE)
        # else: # Use globally loaded models if language matches (optimization)
        #     if whisperx_align_metadata.get('language') == detected_language:
        #         model_a = whisperx_align_model_a
        #         metadata = whisperx_align_metadata
        #     else: # Reload if language is different
        #         model_a, metadata = whisperx.load_align_model(language_code=detected_language, device=DEVICE)

        # result = whisperx.align(result["segments"], model_a, metadata, audio_path, DEVICE)
        # logger.info("Transcription alignment completed.")

        # 5. Diarization
        logger.info("Starting speaker diarization...")
        diarize_segments = diarize_model(audio_path)
        logger.info("Speaker diarization completed.")

        # 6. Assign speakers
        result = whisperx.assign_word_speakers(diarize_segments, result)
        logger.info("Speakers assigned to transcribed segments.")

        # 7. Extract timestamps, text, speaker IDs
        transcript_with_speakers = [
            {
                "start": segment["start"],
                "end": segment["end"],
                "text": segment["text"],
                "speaker": segment.get("speaker", "SPEAKER_00")
            }
            for segment in result["segments"]
        ]

        # 8. Collect and save speaker audio samples
        speaker_sample_paths = _extract_speaker_samples(result["segments"], audio_clip, temp_dir)

        return transcript_with_speakers, detected_language, background_audio_path, speaker_sample_paths

    except Exception as e:
        logger.error(f"❌ Transcription pipeline failed: {e}", exc_info=True)
        raise # Re-raise to be handled by orchestrator
    finally:
        if video_clip:
            video_clip.close()
        if audio_clip:
            audio_clip.close()
        if os.path.exists(audio_path):
            os.remove(audio_path) # Clean up extracted audio file

def get_translation_model_id(source_language: str, target_language: str) -> str:
    """
    Determines the appropriate Hugging Face translation model ID.
    """
    allowable_languages = ["en", "es", "fr", "zh", "de", "it", "pt", "ja", "ko", "ru", "hi", "tr"]

    if source_language not in allowable_languages:
        logger.warning(f"Invalid source language '{source_language}'. Defaulting to 'en'.")
        source_language = "en"
    if target_language not in allowable_languages:
        logger.warning(f"Invalid target language '{target_language}'. Defaulting to 'zh'.")
        target_language = "zh"

    if source_language == target_language:
        # If source and target are same, use a common fallback or raise error
        logger.warning(f"Source and target languages are identical ({source_language}). Translation may be skipped or result in no change.")
        # For simplicity, we can default to a common translation if needed, or handle this case by skipping translation in orchestrator
        # For now, let's still try to find a model but it will just be source-source.
        # This function should ideally only be called if source != target.
        # Returning None or raising an error might be better if no translation is desired.
        # For now, it will return opus-mt-en-en if no change.
        pass

    return f"Helsinki-NLP/opus-mt-{source_language}-{target_language}"

def translate_text(transcription_json: list, source_language: str, target_language: str) -> list:
    """
    Translates text segments in parallel using a Hugging Face translation pipeline.
    """
    if not transcription_json:
        logger.warning("No transcription segments to translate. Returning empty list.")
        return []

    translation_model_id = get_translation_model_id(source_language, target_language)
    logger.info(f"Loading translation pipeline model: {translation_model_id}")
    translator = pipeline("translation", model=translation_model_id)

    def _translate_single_entry(entry: dict) -> dict:
        original_text = entry["text"]
        translated_text = translator(original_text)[0]['translation_text']
        return {
            "start": entry["start"],
            "original": original_text,
            "translated": translated_text,
            "end": entry["end"],
            "speaker": entry["speaker"]
        }

    translated_segments = []
    # Use ThreadPoolExecutor for parallel translation
    with concurrent.futures.ThreadPoolExecutor() as executor:
        futures = [executor.submit(_translate_single_entry, entry) for entry in transcription_json]
        for future in concurrent.futures.as_completed(futures):
            try:
                translated_segments.append(future.result())
            except Exception as e:
                logger.error(f"Error during parallel translation of a segment: {e}", exc_info=True)
                # Depending on robustness needs, you might want to log and skip, or re-raise
                raise # Re-raise to signal failure

    translated_segments.sort(key=lambda x: x["start"]) # Ensure order by start time
    logger.info(f"Translated {len(translated_segments)} segments.")
    return translated_segments

def _create_subtitle_clip_pil(text: str, start_time: float, end_time: float, video_width: int, video_height: int, font_path: str):
    """
    Creates a MoviePy ImageClip for a subtitle using PIL for rendering text with outline.
    """
    try:
        subtitle_width = int(video_width * 0.8)
        # Adjust font size based on video height and aspect ratio (to handle portrait videos)
        # A good starting point is proportional to video height, maybe slightly smaller for wider videos
        base_font_size = video_height // 22 # Roughly 1/22nd of height
        if (video_width / video_height) > 16/9: # Very wide videos
            subtitle_font_size = int(base_font_size * 0.8)
        elif (video_width / video_height) < 9/16: # Very tall videos (portrait)
            subtitle_font_size = int(base_font_size * 1.2)
        else:
            subtitle_font_size = int(base_font_size)

        font = ImageFont.truetype(font_path, subtitle_font_size)
        outline_width = max(1, int(subtitle_font_size * 0.05)) # Outline proportional to font size

        # Render text to determine actual size with word wrapping
        dummy_img = Image.new("RGBA", (subtitle_width, 1), (0, 0, 0, 0))
        draw = ImageDraw.Draw(dummy_img)

        lines = []
        line = ""
        words = text.split()
        for word in words:
            test_line = f"{line} {word}".strip()
            # Use textlength for PIL 9.2.0+ (was textsize)
            try:
                w = draw.textlength(test_line, font=font)
            except AttributeError: # Fallback for older PIL
                w, _ = draw.textsize(test_line, font=font)
            
            if w <= subtitle_width - (outline_width * 4): # Account for outline padding
                line = test_line
            else:
                lines.append(line)
                line = word
        lines.append(line)
        
        # Calculate total height for the image
        line_heights = []
        for l in lines:
            try:
                bbox = draw.textbbox((0, 0), l, font=font)
                line_heights.append(bbox[3] - bbox[1])
            except AttributeError: # Fallback for older PIL
                _, h = draw.textsize(l, font=font)
                line_heights.append(h)

        total_height = sum(line_heights) + (len(lines) - 1) * 5 + 2 * outline_width # Add some line spacing and outline padding

        # Create the actual image
        img = Image.new("RGBA", (subtitle_width, total_height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        def draw_text_with_outline_helper(draw_obj, pos, txt, fnt, fill_color, outline_color, out_width):
            x, y = pos
            for dx in range(-out_width, out_width + 1):
                for dy in range(-out_width, out_width + 1):
                    if dx != 0 or dy != 0:
                        draw_obj.text((x + dx, y + dy), txt, font=fnt, fill=outline_color)
            draw_obj.text((x, y), txt, font=fnt, fill=fill_color)

        y_offset = outline_width # Start with some padding
        for idx, line in enumerate(lines):
            # Calculate text width to center
            try:
                bbox = draw.textbbox((0, 0), line, font=font)
                w = bbox[2] - bbox[0]
            except AttributeError:
                w, _ = draw.textsize(line, font=font)
            
            x_pos = (subtitle_width - w) // 2
            draw_text_with_outline_helper(draw, (x_pos, y_offset), line, font, "yellow", "black", outline_width)
            y_offset += line_heights[idx] + 5 # Move down for next line

        img_np = np.array(img)
        margin = int(video_height * 0.05) # Margin from bottom
        
        # Create ImageClip
        img_clip = moviepy.editor.ImageClip(img_np)
        
        # Position the text clip centered horizontally, with margin from bottom
        final_txt_clip = (
            img_clip
            .set_start(start_time)
            .set_duration(end_time - start_time)
            .set_position(("center", video_height - img_clip.size[1] - margin))
            .set_opacity(0.9)
        )
        return final_txt_clip

    except Exception as e:
        logger.error(f"❌ Failed to create subtitle clip for text '{text[:50]}...': {e}", exc_info=True)
        return None

def solve_optimal_alignment(original_segments: list, generated_durations: list, total_duration: float) -> list:
    """
    Aligns speech segments using quadratic programming (convex optimization).
    If optimization fails, applies a greedy fallback strategy.
    Modifies segments in-place with new start/end times.
    """
    N = len(original_segments)
    if N == 0:
        return original_segments
    if not generated_durations or len(generated_durations) != N:
        logger.error("Generated durations list is empty or does not match original segments count.")
        # Fallback to a simpler approach if generated_durations is invalid
        for i in range(N):
            original_segments[i]['start'] = round(original_segments[i]['start'], 3)
            original_segments[i]['end'] = round(original_segments[i]['start'] + generated_durations[i] if i < len(generated_durations) else (original_segments[i]['end'] - original_segments[i]['start']), 3)
        return original_segments
        
    d = np.array(generated_durations)
    m = np.array([(seg['start'] + seg['end']) / 2 for seg in original_segments])

    try:
        s = cp.Variable(N) # start times
        objective = cp.Minimize(cp.sum_squares(s + d / 2 - m))

        constraints = [s[0] >= 0] # First segment starts at or after 0
        for i in range(N - 1):
            constraints.append(s[i] + d[i] <= s[i + 1]) # Segments must not overlap
        constraints.append(s[N - 1] + d[N - 1] <= total_duration) # Last segment ends within total duration

        problem = cp.Problem(objective, constraints)
        problem.solve(solver=cp.ECOS) # ECOS is generally robust for this type of problem

        if s.value is None:
            raise ValueError("Convex solver failed to find a solution.")

        # Apply optimized start/end times
        for i in range(N):
            original_segments[i]['start'] = round(s.value[i], 3)
            original_segments[i]['end'] = round(s.value[i] + d[i], 3)
            logger.debug(
                f"[OPT] Segment {i}: duration={d[i]:.2f}s | start={original_segments[i]['start']:.2f}s | "
                f"end={original_segments[i]['end']:.2f}s | original_mid={m[i]:.2f}s"
            )

    except Exception as e:
        logger.warning(f"⚠️ Optimal alignment failed: {e}. Falling back to greedy alignment.", exc_info=True)
        # Greedy fallback logic
        for i in range(N):
            orig_start = original_segments[i]['start']
            orig_end = original_segments[i]['end']
            orig_mid = (orig_start + orig_end) / 2
            gen_duration = generated_durations[i]
            orig_duration = orig_end - orig_start

            new_start = orig_start
            new_end = orig_start + gen_duration

            if gen_duration < orig_duration:
                # If generated is shorter, center it within original duration
                new_start = orig_mid - gen_duration / 2
                new_end = orig_mid + gen_duration / 2
            else:
                # If generated is longer, stretch it from original boundaries
                new_start = orig_start - (gen_duration - orig_duration) / 2
                new_end = orig_end + (gen_duration - orig_duration) / 2

            # Ensure non-overlap with previous segment
            if i > 0:
                prev_end = original_segments[i - 1]['end']
                if new_start < prev_end:
                    new_start = prev_end # Start immediately after previous
                    new_end = new_start + gen_duration # Adjust end to maintain duration
            
            # Ensure not exceeding total duration for the last segment
            if i == N - 1 and new_end > total_duration:
                new_end = total_duration
                new_start = max(0, new_end - gen_duration) # Adjust start to maintain duration if possible

            original_segments[i]['start'] = round(new_start, 3)
            original_segments[i]['end'] = round(new_end, 3)

            logger.debug(
                f"[FALLBACK] Segment {i}: duration={gen_duration:.2f}s | start={new_start:.2f}s | "
                f"end={new_end:.2f}s | original_mid={orig_mid:.2f}s"
            )

    return original_segments

def _generate_voiceover_openai(full_text: str, language: str, desired_speed: float, output_audio_path: str):
    """
    Generates voiceover using OpenAI TTS API.
    """
    if not openai_client:
        raise RuntimeError("OpenAI client not initialized. Cannot generate voiceover.")

    voice = get_config_value("general_settings.tts_default_voice", "alloy") # Get voice from config
    model = "tts-1" # OpenAI TTS model name
 
    max_retries = 3
    retry_count = 0

    while retry_count < max_retries:
        try:
            response = openai_client.audio.speech.create(
                model=model,
                voice=voice,
                input=full_text,
                speed=desired_speed
            )
            with open(output_audio_path, 'wb') as f:
                for chunk in response.iter_bytes():
                    f.write(chunk)
            logger.info(f"OpenAI voiceover generated successfully for {output_audio_path}")
            return
        except Exception as e:
            retry_count += 1
            logger.error(f"Error generating OpenAI voiceover (retry {retry_count}/{max_retries}): {e}")
            time.sleep(2 * retry_count) # Exponential backoff

    raise ValueError(f"Failed to generate OpenAI voiceover after {max_retries} retries.")

def _generate_voiceover_coqui_xtts(full_text: str, target_language: str, speaker_wav_path: str, output_audio_path: str):
    """
    Generates voiceover using Coqui XTTS model with voice cloning.
    """
    if not coqui_tts_model:
        raise RuntimeError("Coqui XTTS model not loaded. Cannot generate voiceover.")
    if not os.path.exists(speaker_wav_path):
        raise FileNotFoundError(f"Speaker sample WAV not found: {speaker_wav_path}")
    
    try:
        # Check if the target language is supported by the XTTS model
        if target_language not in coqui_tts_model.synthesizer.tts_model.language_manager.name_to_id.keys():
            supported_langs = list(coqui_tts_model.synthesizer.tts_model.language_manager.name_to_id.keys())
            logger.warning(f"Target language '{target_language}' not supported by XTTS. Supported: {supported_langs}. Falling back to OpenAI.")
            raise ValueError(f"Language {target_language} not supported by XTTS.")

        coqui_tts_model.tts_to_file(
            text=full_text,
            speaker_wav=speaker_wav_path,
            language=target_language,
            file_path=output_audio_path,
            # speed parameter might need to be mapped/scaled for Coqui XTTS
            # Coqui often uses 'speed' as a factor, not absolute. Here we are using a general TTS specific speed parameter if supported
            # The 'speed' parameter is part of XTTS, but its range might be different from OpenAI's.
            # We'll assume a direct mapping for now, but in production, you might need to test/tune.
            # speed=desired_speed # Uncomment if XTTS supports a similar 'speed' parameter directly
            split_sentences=True # Important for natural flow
        )
        logger.info(f"Coqui XTTS voiceover generated successfully for {output_audio_path}")
    except Exception as e:
        logger.error(f"❌ Coqui XTTS voice cloning failed: {e}. Attempting fallback to OpenAI.", exc_info=True)
        raise # Re-raise to trigger fallback in _process_segment_for_voiceover

def _process_segment_for_voiceover(entry: dict, i: int, video_dimensions: tuple[int, int], process_mode: int, 
                                    target_language: str, font_path: str, temp_dir: str, speaker_sample_paths: dict):
    """
    Helper function to process a single translated segment for subtitles and voiceover.
    This function is called in parallel.
    """
    logger.debug(f"Processing segment {i} for voiceover: {entry}")
    video_width, video_height = video_dimensions
    txt_clip = None
    audio_segment_clip = None
    actual_duration = 0.0
    
    # 1. Create Subtitle Clip (if needed)
    if True: # Assuming subtitles are always attempted if desired, and filtered later
        try:
            txt_clip = _create_subtitle_clip_pil(entry["translated"], entry["start"], entry["end"], video_width, video_height, font_path)
            if txt_clip is None: # If subtitle creation failed but didn't raise
                logger.warning(f"Subtitle clip could not be created for entry {i}.")
        except Exception as e:
            logger.error(f"Error creating subtitle clip for segment {i}: {e}", exc_info=True)
            txt_clip = None # Ensure it's None on error

    # 2. Generate Voiceover (if process_mode allows)
    if process_mode >= 2: # 2: Basic TTS, 3: Voice Cloning
        segment_audio_path = os.path.join(temp_dir, f"segment_{i}_voiceover.wav")
        desired_speed = entry.get('speed', 1.0) # Use calculated speed or default to 1.0

        try:
            # Try Coqui XTTS (voice cloning) if process_mode is 3 and speaker sample exists
            if process_mode == 3 and speaker_sample_paths and entry.get("speaker") in speaker_sample_paths:
                speaker = entry["speaker"]
                speaker_wav_path = speaker_sample_paths[speaker]
                _generate_voiceover_coqui_xtts(entry['translated'], target_language, speaker_wav_path, segment_audio_path)
            else:
                # Fallback to OpenAI TTS for non-cloned or if XTTS fails/not configured
                logger.info(f"Using OpenAI TTS for segment {i}.")
                _generate_voiceover_openai(entry['translated'], target_language, desired_speed, segment_audio_path)

            if not os.path.exists(segment_audio_path):
                raise FileNotFoundError(f"Voiceover file not generated by TTS at: {segment_audio_path}")

            audio_segment_clip = AudioFileClip(segment_audio_path)
            actual_duration = audio_segment_clip.duration

        except Exception as e:
            logger.error(f"❌ Failed to generate audio segment for entry {i}: {e}", exc_info=True)
            audio_segment_clip = None # Ensure it's None on error
            # If voiceover generation fails, we might still want to proceed with just subtitles
            # The orchestrator will log this as a warning or error, but not necessarily halt

    return i, txt_clip, audio_segment_clip, actual_duration

def calculate_speech_pacing_and_durations(translated_json_raw: list, source_language: str, target_language: str, k: float = 3.0, default_prior_speed: float = 5.0) -> list:
    """
    Calculates and adds 'speed' (relative, 1.0 = normal speed) and 'target_duration' (sec)
    to each segment in the translated JSON. Uses shrinkage-based estimation,
    language stretch ratios, and optional style modifiers.
    Speeds are clamped to [0.85, 1.7] to avoid unnatural TTS behavior.
    """
    if not translated_json_raw:
        logger.warning("No translated segments to calculate speech pacing. Returning empty list.")
        return []

    translated_json = copy.deepcopy(translated_json_raw)

    # Prior average speech speeds by (category, target language) - Example values, tune as needed
    priors = {
        ("drama", "en"): 5.0, ("drama", "zh"): 4.5,
        ("tutorial", "en"): 5.2, ("tutorial", "zh"): 4.8,
        ("shortplay", "en"): 5.1, ("shortplay", "zh"): 4.7,
        ("news", "en"): 5.5, ("news", "es"): 5.0
    }

    # Adjustment ratio based on language pair (source → target) - Example values, tune as needed
    lang_ratio = {
        ("zh", "en"): 0.85, ("en", "zh"): 1.15,
        ("zh", "ja"): 1.05, ("en", "ja"): 0.9,
        ("es", "en"): 1.0, ("en", "es"): 0.95
    }

    # Optional style modulation factor
    style_modifiers = {
        "dramatic": 0.9, "urgent": 1.1, "neutral": 1.0, "fast": 1.2, "slow": 0.8
    }

    for idx, entry in enumerate(translated_json):
        start, end = float(entry.get("start", 0)), float(entry.get("end", 0))
        duration = max(0.1, end - start) # Ensure duration is at least 0.1 to avoid division by zero

        original_text = entry.get("original", "")
        translated_text = entry.get("translated", "")
        category = entry.get("category", "drama").lower() # Default to drama if not provided
        source_lang = source_language.lower()
        target_lang = target_language.lower()
        style = entry.get("style", "neutral").lower()

        # Observed speed from original text
        base_text_len = len(original_text) if original_text else len(translated_text)
        obs_speed = base_text_len / duration if duration > 0 else 0

        # Prior speed
        prior_speed = priors.get((category, target_lang), default_prior_speed)

        # Shrinkage estimation
        if duration > 0:
            shrink_speed = (duration * obs_speed + k * prior_speed) / (duration + k)
        else: # Handle zero duration segments (unlikely if max(0.1, duration) is used)
            shrink_speed = prior_speed

        # Language pacing adjustment
        ratio = lang_ratio.get((source_lang, target_lang), 1.0)
        adjusted_speed = shrink_speed * ratio

        # Style modulation
        mod = style_modifiers.get(style, 1.0)
        adjusted_speed *= mod

        # Final relative speed (normalized to a baseline, e.g., OpenAI TTS default)
        # Assuming 1.0 is "normal" speed for the TTS engine.
        # This relative_speed is what you'd pass to the TTS speed parameter.
        relative_speed = adjusted_speed / prior_speed # Or relative to some conceptual "normal" chars/sec

        # Clamp relative speed to [0.85, 1.7] for natural TTS output
        relative_speed = max(0.85, min(1.7, relative_speed))

        # Compute target duration for synthesis based on estimated char/sec speed
        # If the text is empty, duration should be minimal or 0.
        target_chars = len(translated_text)
        target_duration = round(target_chars / adjusted_speed, 2) if adjusted_speed > 0 else 0.01
        target_duration = max(0.01, target_duration) # Minimum duration for a segment

        # Logging
        logger.debug(
            f"[Segment {idx}] text_len={base_text_len} | dur={duration:.2f}s | obs_speed={obs_speed:.2f} | prior={prior_speed:.2f} | "
            f"shrinked={shrink_speed:.2f} | lang_ratio={ratio} | style_mod={mod} | "
            f"adj_speed={adjusted_speed:.2f} | rel_speed={relative_speed:.2f} | "
            f"target_dur={target_duration:.2f}s"
        )

        entry["speed"] = round(relative_speed, 3)
        entry["target_duration"] = target_duration

    return translated_json

def add_transcript_voiceover(
    video_path: str,
    translated_json: list,
    output_path: str,
    process_mode: int, # 0=No VO/Sub, 1=Subtitles Only, 2=TTS, 3=Voice Clone
    target_language: str,
    subtitles_enabled: bool,
    temp_dir: str, # Pass temp_dir from orchestrator
    background_audio_path: str = None, # Path to background audio from transcription step
    speaker_sample_paths: dict = None # Dict of speaker_id -> path to sample audio
) -> tuple[str, list]:
    """
    Adds subtitles and/or voiceover to a video based on translated JSON data.
    Aligns generated audio/subtitles to the original video timing.
    Returns:
    - output_path (str): Path to the final processed video.
    - error_messages (list): List of errors encountered during processing.
    """
    if not translated_json:
        logger.warning("No translated segments provided. Skipping voiceover/subtitle generation.")
        # We should still create a video, just without additional audio/subtitles
        video_clip = VideoFileClip(video_path)
        video_clip.write_videofile(output_path, codec="libx264", audio_codec="aac")
        video_clip.close()
        return output_path, ["No translated segments provided, outputting original video with original audio."]


    video_clip = None # Initialize to None for finally block
    error_messages = []
    
    # Define font path (consider making this configurable via env var)
    # Ensure this font file is available in your Azure Function App deployment
    # For example, place it in the function's root directory or a /fonts subfolder
    font_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "NotoSansSC-Regular.ttf")
    if not os.path.exists(font_path):
        logger.error(f"Subtitle font not found at {font_path}. Subtitles may not render correctly.")
        # Fallback to a default font if possible, or handle gracefully

    try:
        video_clip = VideoFileClip(video_path)
        video_width, video_height = video_clip.w, video_clip.h
        total_video_duration = video_clip.duration

        text_clips = []
        audio_segment_clips_for_composite = []
        generated_durations_for_alignment = []

        # Use ThreadPoolExecutor for parallel processing of segments (subtitles + voiceover)
        with concurrent.futures.ThreadPoolExecutor() as executor:
            futures = [
                executor.submit(_process_segment_for_voiceover, entry, i, (video_width, video_height),
                                process_mode, target_language, font_path, temp_dir, speaker_sample_paths)
                for i, entry in enumerate(translated_json)
            ]

            results_raw = []
            for future in concurrent.futures.as_completed(futures):
                try:
                    results_raw.append(future.result())
                except Exception as e:
                    err_msg = f"Unexpected error processing segment: {e}"
                    logger.error(err_msg, exc_info=True)
                    error_messages.append(err_msg)

        # Sort results by original index to maintain order
        results_raw.sort(key=lambda x: x[0])

        for i, txt_clip, audio_segment_clip, actual_duration in results_raw:
            if subtitles_enabled and txt_clip:
                text_clips.append(txt_clip)
            if audio_segment_clip: # Check if audio was successfully generated for this segment
                audio_segment_clips_for_composite.append(audio_segment_clip)
                generated_durations_for_alignment.append(actual_duration)
            else: # If audio failed, provide a placeholder duration for alignment to avoid index mismatch
                # Use original segment duration or a very small default
                original_duration = translated_json[i]['end'] - translated_json[i]['start']
                generated_durations_for_alignment.append(max(0.1, original_duration))
                error_messages.append(f"Voiceover generation failed for segment {i}. Using original duration for alignment.")


        # 1. Temporal Alignment
        # Modify `translated_json` in-place with new `start` and `end` times
        # based on generated audio durations, respecting original boundaries as much as possible.
        final_aligned_segments = solve_optimal_alignment(
            translated_json, generated_durations_for_alignment, total_video_duration
        )

        # 2. Apply Aligned Timings to Audio Clips
        # Now re-set start/end times for audio clips based on the optimized alignment
        final_audio_clips = []
        # Ensure we iterate through the 'results_raw' in correct order,
        # and match them to 'final_aligned_segments' by their original index
        for i, entry in enumerate(final_aligned_segments):
            # Find the original audio clip from `results_raw` based on index `i`
            # The result_raw[i] contains (original_index, txt_clip, audio_segment_clip, actual_duration)
            original_audio_clip_from_result = results_raw[i][2]

            if original_audio_clip_from_result:
                # Set the start and duration based on the new, aligned times
                final_audio_clip = original_audio_clip_from_result.set_start(entry['start']).set_duration(entry['end'] - entry['start'])
                final_audio_clips.append(final_audio_clip)

        # Build the final video with composite elements
        final_video_clip = CompositeVideoClip([video_clip] + text_clips)

        # 3. Composite Audio
        if final_audio_clips:
            try:
                voice_audio_composite = CompositeAudioClip(final_audio_clips)
                # Ensure the composite audio matches the video duration
                voice_audio_composite = voice_audio_composite.set_duration(total_video_duration)

                final_audio = None
                if background_audio_path and os.path.exists(background_audio_path):
                    background_audio_clip = AudioFileClip(background_audio_path).set_duration(total_video_duration)
                    # Mix voice audio over background audio (voice_audio_composite is foreground)
                    final_audio = CompositeAudioClip([background_audio_clip, voice_audio_composite])
                else:
                    final_audio = voice_audio_composite

                final_video_clip = final_video_clip.set_audio(final_audio)

            except Exception as e:
                err_msg = f"❌ Failed to composite audio: {e}"
                logger.error(err_msg, exc_info=True)
                error_messages.append(err_msg)
                # Fallback to video with original audio if new audio compositing fails
                final_video_clip = final_video_clip.set_audio(video_clip.audio)
        else:
            logger.info("No audio segments generated for voiceover. Using original video audio.")
            final_video_clip = final_video_clip.set_audio(video_clip.audio)


        # Write final video
        logger.info(f"Writing final video to: {output_path}")
        final_video_clip.write_videofile(output_path, codec="libx264", audio_codec="aac", fps=video_clip.fps) # Preserve original FPS

        return output_path, error_messages

    except Exception as e:
        err_msg = f"❌ An error occurred during add_transcript_voiceover: {e}"
        logger.error(err_msg, exc_info=True)
        error_messages.append(err_msg)
        raise # Re-raise to be handled by orchestrator
    finally:
        if video_clip:
            video_clip.close()