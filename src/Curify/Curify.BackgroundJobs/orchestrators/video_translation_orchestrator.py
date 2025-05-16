import logging
import os
import uuid
import shutil
import time

# Import utilities from the parent 'utils' package
from ..utils.blob_utils import download_blob, upload_blob
from ..utils.callback_utils import send_callback_status
from ..utils.core_ai_utils import (
    transcribe_video_with_speakers,
    translate_text,
    calculate_speech_pacing_and_durations, # Renamed function
    add_transcript_voiceover
)
from ..utils.temp_utils import get_temp_dir, cleanup_temp_dir
from ..utils.version_utils import get_version_info
from ..utils.video_metadata_utils import extract_video_metadata

logger = logging.getLogger(__name__)

def video_translation_orchestrator(video_data: dict) -> None:
    """
    Orchestrates the full video translation workflow:
    1. Downloads original video.
    2. Extracts basic video metadata.
    3. Transcribes audio (ASR) & detects source language & extracts background audio.
    4. Translates transcription (MT).
    5. Calculates optimal speech pacing.
    6. Generates voiceover/dubbing and combines with video.
    7. Uploads processed video.
    8. Sends granular status callbacks to the API.
    """
    version_info = get_version_info()
    core_ai_version = version_info.get("core_ai_version", "unknown")
    function_app_version = version_info.get("function_app_version", "unknown")
    logger.info(f"Starting full translation with Core AI v{core_ai_version}, Function App v{function_app_version}")

    source_video_id = video_data.get('sourceVideoId')
    target_video_id = video_data.get('targetVideoId')
    source_file_path_url = video_data.get('sourceFilePath') # This is the blob URL/path
    target_language = video_data.get('targetLanguage')
    audio_option = video_data.get('audioOption') # Process mode (0=No VO/Sub, 1=Subtitles Only, 2=TTS, 3=Voice Clone)
    speaker_count = video_data.get('speakerCount') # Keep for future use if needed, not directly used in core_ai_utils now
    subtitles_enabled = video_data.get('subtitlesEnabled')
    job_type = video_data.get('jobType') # Not used in core_ai, but might be relevant for callbacks/logging
    user_id = video_data.get('userId') # Not used in core_ai, but might be relevant for callbacks/logging
    callback_url = video_data.get('callbackUrl')

    processed_video_url = None
    error_details = None
    local_input_video_path = None
    local_output_video_path = None
    temp_dir = None
    extracted_video_metadata = {}
    transcription_json = []
    translated_json = []
    source_language_detected = None
    background_audio_path = None
    speaker_sample_paths = None
    add_voiceover_errors = [] # To capture errors from add_transcript_voiceover

    try:
        if target_video_id is None:
            target_video_id = source_video_id
            logger.info(f"TargetVideoId is null, defaulting to SourceVideoId: {target_video_id}")

        # 0. Initial Status Update
        send_callback_status(
            callback_url, target_video_id, "Processing", "Video processing initiated.",
            core_ai_version=core_ai_version, function_app_version=function_app_version
        )

        temp_dir = get_temp_dir()
        logger.info(f"Temporary directory created: {temp_dir}")

        # 1. Download original video
        send_callback_status(callback_url, target_video_id, "Downloading", "Downloading original video from storage.")
        local_input_video_path = download_blob(source_file_path_url, temp_dir)
        if not local_input_video_path or not os.path.exists(local_input_video_path):
            raise Exception(f"Failed to download source video from {source_file_path_url}")
        logger.info(f"Video downloaded to local path: {local_input_video_path}")
        send_callback_status(callback_url, target_video_id, "Download_Completed", "Original video downloaded successfully.")

        # 2. Extract basic video metadata
        send_callback_status(callback_url, target_video_id, "AnalyzingVideo", "Extracting video metadata (duration, dimensions).")
        extracted_video_metadata = extract_video_metadata(local_input_video_path)
        logger.info(f"Video metadata extracted: {extracted_video_metadata}")
        send_callback_status(callback_url, target_video_id, "VideoAnalysis_Completed", "Video metadata extraction complete.", video_metadata=extracted_video_metadata)

        # 3. Transcribe audio (ASR), detect source language, and extract background audio
        send_callback_status(callback_url, target_video_id, "Transcribing", "Starting audio transcription and speaker diarization.")
        transcription_json, source_language_detected, background_audio_path, speaker_sample_paths = \
            transcribe_video_with_speakers(local_input_video_path, temp_dir)
        
        if not transcription_json:
            raise Exception("Transcription failed or returned empty results.")
        logger.info(f"Transcription completed. Detected language: {source_language_detected}")
        send_callback_status(callback_url, target_video_id, "Transcription_Completed", "Audio transcription and diarization complete.", source_language=source_language_detected)

        # 4. Translate transcription (MT)
        send_callback_status(callback_url, target_video_id, "Translating", "Starting text translation.")
        translated_json = translate_text(transcription_json, source_language_detected, target_language)
        if not translated_json:
            raise Exception("Translation failed or returned empty results.")
        logger.info(f"Translation completed for target language: {target_language}")
        send_callback_status(callback_url, target_video_id, "Translation_Completed", "Text translation complete.")

        # 5. Calculate speech pacing for temporal alignment (NEW STEP/RENAMED)
        send_callback_status(callback_url, target_video_id, "PacingCalculation", "Calculating optimal speech pacing and durations.")
        # This function modifies translated_json in-place by adding 'speed' and 'target_duration'
        translated_json_with_pacing = calculate_speech_pacing_and_durations(translated_json, source_language_detected, target_language)
        logger.info("Speech pacing calculation complete.")
        # No specific callback for this, as it's an intermediate step before final dubbing.

        # 6. Generate voiceover/dubbing and combine with video
        send_callback_status(callback_url, target_video_id, "Dubbing", "Generating voiceover/subtitles and combining with video.")
        local_output_video_name = f'processed_{target_video_id}_{uuid.uuid4()}.mp4'
        local_output_video_path = os.path.join(temp_dir, local_output_video_name)

        final_output_video_path, add_voiceover_errors = add_transcript_voiceover(
            local_input_video_path,
            translated_json_with_pacing, # Use segments with calculated pacing
            local_output_video_path,
            audio_option, # process_mode
            target_language,
            subtitles_enabled,
            temp_dir, # Pass temp_dir
            background_audio_path=background_audio_path,
            speaker_sample_paths=speaker_sample_paths
        )
        if not final_output_video_path or not os.path.exists(final_output_video_path):
            raise Exception("Video combining failed or output file not found.")
        
        if add_voiceover_errors:
            logger.warning(f"Warnings/errors during voiceover/subtitle embedding: {'; '.join(add_voiceover_errors)}")
        
        logger.info(f"Video combining and voiceover/subtitle embedding completed.")
        send_callback_status(callback_url, target_video_id, "Dubbing_Completed", "Voiceover and video combining complete.")

        # 7. Upload processed video back to Blob Storage
        send_callback_status(callback_url, target_video_id, "Uploading", "Uploading processed video to storage.")
        processed_video_url = upload_blob(final_output_video_path, target_video_id)
        if not processed_video_url:
            raise Exception("Failed to upload processed video to blob storage.")
        logger.info(f"Processed video uploaded to: {processed_video_url}")
        send_callback_status(callback_url, target_video_id, "Upload_Completed", "Processed video uploaded successfully.")

        # 8. Final Success Callback
        final_message = "Video processing completed successfully."
        if add_voiceover_errors:
            final_message += " (with some warnings during voiceover/subtitles)."
        
        send_callback_status(
            callback_url, target_video_id, "Completed", final_message,
            processed_video_url=processed_video_url, translated_json=translated_json_with_pacing,
            core_ai_version=core_ai_version, function_app_version=function_app_version,
            source_language=source_language_detected,
            video_metadata=extracted_video_metadata
        )

    except Exception as e:
        error_details = f"Processing failed: {str(e)}"
        logger.error(f"Error during video_translation_orchestrator for video {target_video_id}: {error_details}", exc_info=True)
        send_callback_status(
            callback_url, target_video_id, "Failed", "Video processing failed.",
            error_details=error_details,
            core_ai_version=core_ai_version, function_app_version=function_app_version
        )
        raise
    finally:
        if temp_dir:
            cleanup_temp_dir(temp_dir)
            logger.info(f"Cleaned up temporary resources for video {target_video_id}.")