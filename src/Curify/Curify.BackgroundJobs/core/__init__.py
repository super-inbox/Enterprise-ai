from datetime import datetime
import logging
import os
import re
import time
import numpy as np
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline
import concurrent
from moviepy import AudioArrayClip, AudioFileClip, CompositeAudioClip, CompositeVideoClip, TextClip, VideoFileClip, concatenate_audioclips
import whisper


font_path = "./NotoSansSC-Regular.ttf"
# client = OpenAI(
#     api_key= os.environ.get("openAI_api_key"),  # This is the default and can be omitted
# )

CACHE_DIR = "./video_cache"
if not os.path.exists(CACHE_DIR):
    os.mkdir(CACHE_DIR)

def get_video_path(family_id, video_id):
    return os.path.join(CACHE_DIR, str(family_id), str(video_id))     

def upload_and_manage(file_path, target_language, target_id, family_id, file_name, mode=False):
    file = open(file_path, "r")
    if file is None:
        logging.error("No file uploaded. Please upload a video/audio file.")
        return [], "No file uploaded. Please upload a video/audio file."

    try:
        start_time = time.time()  # Start the timer
        video_dir = get_video_path(family_id, target_id)
        os.makedirs(video_dir, exist_ok=True)
        new_file_name = f'{int(datetime.now().timestamp())}_{file_name}'
        # Define paths for audio and output files
        output_video_path = os.path.join(video_dir, new_file_name)

        # Step 1: Transcribe audio from uploaded media file and get timestamps
        transcription_json, source_language = transcribe_video(file_path, video_dir)

        # Step 2: Translate the transcription
        translated_json = translate_text(transcription_json, source_language, target_language)
        print(translated_json)

        # Step 3: Add transcript to video based on timestamps
        add_transcript_voiceover(file_path, translated_json, output_video_path, mode, target_language)

        # Calculate elapsed time
        elapsed_time = time.time() - start_time
        logging.info(f"Processing completed in {elapsed_time:.2f} seconds.")

        return translated_json, output_video_path

    except Exception as e:
        logging.error(f"An error occurred: {str(e)}")
        return [], f"An error occurred: {str(e)}"
    
    
def transcribe_video(video_path, local_path):
    # Load the video file and extract audio
    video = VideoFileClip(video_path)
    audio_path = os.path.join(local_path, "audio.wav")
    video.audio.write_audiofile(audio_path)

    # Load Whisper model
    model = whisper.load_model("base")  # Options: tiny, base, small, medium, large

    # Transcribe with Whisper
    result = model.transcribe(audio_path, word_timestamps=True)
    
    # Extract timestamps, text, and compute word count
    total_words = 0
    total_duration = 0
    transcript_with_timestamps = []
    
    for segment in result["segments"]:
        start = segment["start"]
        end = segment["end"]
        text = segment["text"]

        transcript_with_timestamps.append({
            "start": start,
            "end": end,
            "text": text
        })

        word_count = count_words_or_characters(text)
        total_words += word_count
        total_duration += (end - start)
    
    # Compute average words per second
    avg_words_per_second = total_words / total_duration if total_duration > 0 else 0
    
    # Add total statistics to the result
    transcript_stats = {
        "total_words": total_words,
        "total_duration": total_duration,
        "avg_words_per_second": avg_words_per_second
    }
    
    print(f"Transcription stats:\n{transcript_stats}")
    
    # Get the detected language
    detected_language = result["language"]
    return transcript_with_timestamps, detected_language   


def count_words_or_characters(text):
    # Count non-Chinese words
    non_chinese_words = len(re.findall(r'\b[a-zA-Z0-9]+\b', text))
    
    # Count Chinese characters
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
    
    return non_chinese_words + chinese_chars 


def translate_text(transcription_json, source_language, target_language):
    # Load the translation model for the specified target language
    translation_model_id = get_translation_model(source_language, target_language)
    tokenizer = AutoTokenizer.from_pretrained(translation_model_id)
    model = AutoModelForSeq2SeqLM.from_pretrained(translation_model_id)
    translator = pipeline("translation", model=model, tokenizer=tokenizer)

    # Use ThreadPoolExecutor to parallelize translations
    with concurrent.futures.ThreadPoolExecutor() as executor:
        # Submit all translation tasks and collect results
        translate_func = lambda entry: translate_single_entry(entry, translator)
        translated_json = list(executor.map(translate_func, transcription_json))

    # Sort the translated_json by start time
    translated_json.sort(key=lambda x: x["start"])

    # Log the components being added to translated_json
    for entry in translated_json:
        entry["start"] = float(entry["start"])
        entry["end"] = float(entry["end"])

    return translated_json


def get_translation_model(source_language, target_language):
    """
    Get the translation model based on the source and target language.

    Parameters:
    - target_language (str): The language to translate the content into (e.g., 'es', 'fr').
    - source_language (str): The language of the input content (default is 'en' for English).
    
    Returns:
    - str: The translation model identifier.
    """
    # List of allowable languages
    allowable_languages = ["en", "es", "fr", "zh", "de", "it", "pt", "ja", "ko", "ru"]

    # Validate source and target languages
    if source_language not in allowable_languages:

        # Return a default model if source language is invalid
        source_language = "en"  # Default to 'en'

    if target_language not in allowable_languages:

        # Return a default model if target language is invalid
        target_language = "zh"  # Default to 'zh'

    if source_language == target_language:
        source_language = "en"  # Default to 'en'
        target_language = "zh"  # Default to 'zh'

    # Return the model using string concatenation
    return f"./models/translation_model/{source_language}-{target_language}"


def translate_single_entry(entry, translator):
    original_text = entry["text"]
    translated_text = translator(original_text)[0]['translation_text']
    return {
        "start": entry["start"],
        "original": original_text,
        "translated": translated_text,
        "end": entry["end"]
    }


def add_transcript_voiceover(video_path, translated_json, output_path, add_voiceover=False, target_language="en"):
    """
    Add transcript and voiceover to a video, segment by segment.
    """
    video = VideoFileClip(video_path)
    text_clips = []
    audio_segments = []

    # for entry in translated_json:
    #     # Ensure `entry` is a dictionary with keys "start", "end", and "translated"
    #     if isinstance(entry, dict) and "translated" in entry:
    #         txt_clip = TextClip(
    #             text=entry["translated"],
    #             font=font_path,
    #             method='caption',
    #             color='yellow',
    #             stroke_color='black',  # Border color
    #             stroke_width=2,  # Border thickness
    #             font_size=int(video.h // 20),
    #             size=(int(video.w * 0.8), None)
    #         ).with_start(entry["start"]).with_duration(entry["end"] - entry["start"]).with_position(('bottom')).with_opacity(0.8)
    #         text_clips.append(txt_clip)
    #     else:
    #         raise ValueError(f"Invalid entry format: {entry}")
        
    with concurrent.futures.ThreadPoolExecutor() as executor:
        futures = [executor.submit(process_entry, entry, i, video.w, video.h, add_voiceover, target_language) 
                   for i, entry in enumerate(translated_json)]

        # Collect results with original index i
        results = []
        for future in concurrent.futures.as_completed(futures):
            try:
                i, txt_clip, audio_segment = future.result()
                results.append((i, txt_clip, audio_segment))
            except Exception as e:
                logging.error(f"Error processing entry: {e}")
                
    # Sort by original index i
    results.sort(key=lambda x: x[0])
    
    # Extract sorted clips
    text_clips = [clip for _, clip, _ in results]

    final_video = CompositeVideoClip([video] + text_clips)

    # if add_voiceover:
    #     audio_segments = [segment for i, clip, segment in results if segment is not None]
    #     final_audio = CompositeAudioClip(audio_segments)  # Critical fix
    #     final_audio = final_audio.with_duration(video.duration)

    #     final_video = final_video.with_audio(final_audio)

    final_video.write_videofile(output_path, codec="libx264", audio_codec="aac")


def process_entry(entry, i, video_width, video_height, add_voiceover, target_language):
    # Create text clip for subtitles
    txt_clip = TextClip(
        text=entry["translated"],
        font=font_path,
        method='caption',
        color='yellow',
        stroke_color='black',  # Border color
        stroke_width=2,  # Border thickness
        font_size=int(video_height // 20),
        size=(int(video_width * 0.8), None)
    ).with_start(entry["start"]).with_duration(entry["end"] - entry["start"]).with_position(('bottom')).with_opacity(0.8)

    audio_segment = None
    # if add_voiceover:
    #     segment_audio_path = f"segment_{i}_voiceover.wav"
    #     desired_duration = entry["end"] - entry["start"]
    #     generate_voiceover_OpenAI([entry], target_language, desired_duration, segment_audio_path)
    #     audio_clip = AudioFileClip(segment_audio_path)

    #     if audio_clip.duration < desired_duration:
    #         # Pad with silence if audio is too short
    #         silence_duration = desired_duration - audio_clip.duration

    #         # Concatenate the original audio and silence
    #         audio_clip = concatenate_audioclips([audio_clip, silence(duration=silence_duration)])
        
    #     # Set the audio_segment to the required duration.
    #     audio_segment = audio_clip.with_start(entry["start"]).with_duration(desired_duration)

    return i, txt_clip, audio_segment   


def update_translations(file_path, edited_table, file_name, mode=False):
    """
    Update the translations based on user edits in the Gradio Dataframe.
    """
    file = open(file_path, "r")
    if file is None:
        logging.error("No file uploaded. Please upload a video/audio file.")
        return [], "No file uploaded. Please upload a video/audio file."
        
    try:
        start_time = time.time()  # Start the timer
        video_dir = os.path.dirname(file_path)
        new_file_name = f'{int(datetime.now().timestamp())}_{file_name}'
        
        # Define paths for audio and output files
        output_video_path = os.path.join(video_dir, new_file_name)

        # Convert the edited_table (list of lists) back to list of dictionaries
        updated_translations = [
            {
                "start": row["StartTime"],  # Access by column name
                "translated": row["Text"],
                "end": row["EndTime"]
            }
            for row in edited_table
        ]

        # Call the function to process the video with updated translations
        add_transcript_voiceover(file.name, updated_translations, output_video_path, mode)

        # Calculate elapsed time
        elapsed_time = time.time() - start_time
        logging.info(f"Processing completed in {elapsed_time:.2f} seconds.")

        return output_video_path

    except Exception as e:
        raise ValueError(f"Error updating translations: {e}")
    

# def silence(duration, fps=44100):
#     """
#     Returns a silent AudioClip of the specified duration.
#     """
#     return AudioArrayClip(np.zeros((int(fps*duration), 2)), fps=fps)


# def generate_voiceover_OpenAI(translated_json, language, desired_duration, output_audio_path):
#     """
#     Generate voiceover from translated text for a given language using OpenAI TTS API.
#     """
#     # Concatenate translated text into a single string
#     full_text = " ".join(entry["translated"] for entry in translated_json)

#     # Define the voice based on the language (for now, use 'alloy' as default)
#     voice = "alloy"  # Adjust based on language if needed

#     # Define the model (use tts-1 for real-time applications)
#     model = "tts-1"

#     max_retries = 3
#     retry_count = 0

#     while retry_count < max_retries:
#         try:
#             speed_tts = calculate_speed(full_text, desired_duration)
#             # Create the speech using OpenAI TTS API
#             response = client.audio.speech.create(
#                 model=model,
#                 voice=voice,
#                 input=full_text,
#                 speed=speed_tts
#             )
#             # Save the audio to the specified path
#             with open(output_audio_path, 'wb') as f:
#                 for chunk in response.iter_bytes():
#                     f.write(chunk)
#             logging.info(f"Voiceover generated successfully for {output_audio_path}")
#             break

#         except Exception as e:
#             retry_count += 1
#             logging.error(f"Error generating voiceover (retry {retry_count}/{max_retries}): {e}")
#             time.sleep(5)  # Wait 5 seconds before retrying

#     if retry_count == max_retries:
#         raise ValueError(f"Failed to generate voiceover after {max_retries} retries.")
    

# def calculate_speed(text, desired_duration):
#     # Calculate characters per second
#     char_count = len(text)
#     chars_per_second = char_count / (desired_duration + 0.001)
    
#     # Apply truncated linear function to get speed
#     speed = truncated_linear(chars_per_second)
    
#     return speed


# def truncated_linear(x):
#     if x < 15:
#         return 1
#     elif x > 25:
#         return 1.3
#     else:
#         slope = (1.3 - 1) / (25 - 15)
#         return 1 + slope * (x - 15)