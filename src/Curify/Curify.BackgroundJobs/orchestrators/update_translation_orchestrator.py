import logging
import os
import uuid
import shutil
import time

# Import utilities from the parent 'utils' package
from ..utils.blob_utils import download_blob, upload_blob
from ..utils.callback_utils import send_callback_status
from ..utils.core_ai_utils import (
    calculate_speech_pacing_and_durations, # Renamed function
    add_transcript_voiceover,
    _extract_background_audio, # Directly extract background audio if needed
    _extract_speaker_samples # Directly extract speaker samples if needed
)
from ..utils.temp_utils import get_temp_dir, cleanup_temp_dir
from ..utils.version_utils import get_version_info
from ..utils.video_metadata_utils import extract_video_metadata

logger = logging.getLogger(__name__)

def update_translation_orchestrator(video_data: dict) -> None:
    """
    Orchestrates the update translation workflow:
    1. Downloads original video.
    2. Extracts basic video metadata.
    3. Re-extracts background audio and speaker samples (if voice cloning).
    4. Takes provided translated subtitles JSON.
    5. Calculates optimal speech pacing.
    6. Generates voiceover/dubbing and combines with video.
    7. Uploads processed video.
    8. Sends granular status callbacks to the API.
    """
    version_info = get_version_info()
    core_ai_version = version_info.get("core_ai_version", "unknown")
    function_app_version = version_info.get("function_app_version", "unknown")
    logger.info(f"Starting update translation with Core AI v{core_ai_version}, Function App v{function_app_version}")

    target_video_id = video_data.get('targetVideoId')
    source_file_path_url = video_data.get('sourceFilePath') # URL to the original video file
    translated_subtitles_json_raw = video_data.get('translatedSubtitlesJson') # The new, edited JSON
    target_language = video_data.get('targetLanguage')
    audio_option = video_data.get('audioOption') # Process mode (0=No VO/Sub, 1=Subtitles Only, 2=TTS, 3=Voice Clone)
    subtitles_enabled = video_data.get('subtitlesEnabled')
    callback_url = video_data.get('callbackUrl')
    source_language_from_payload = video_data.get('sourceLanguage') # Important for pacing calculation if not re-transcribing

    processed_video_url = None
    error_details = None
    local_input_video_path = None
    local_output_video_path = None
    temp_dir = None
    extracted_video_metadata = {}
    translated_json_with_pacing = []
    background_audio_path = None
    speaker_sample_paths = None
    add_voiceover_errors = []

    try:
        if not target_video_id or not source_file_path_url or not translated_subtitles_json_raw or \
           not target_language or not callback_url:
            raise ValueError("Missing essential fields in update_translation_orchestrator payload.")
        
        if not isinstance(translated_subtitles_json_raw, list):
            raise ValueError("Invalid format for translatedSubtitlesJson. Expected a list.")


        # 0. Initial Status Update
        send_callback_status(
            callback_url, target_video_id, "Updating", "Video re-dubbing initiated.",
            core_ai_version=core_ai_version, function_app_version=function_app_version
        )

        temp_dir = get_temp_dir()
        logger.info(f"Temporary directory created: {temp_dir}")

        # 1. Download original video (needed as base for voiceover)
        send_callback_status(callback_url, target_video_id, "Downloading", "Downloading original video for re-dubbing.")
        local_input_video_path = download_blob(source_file_path_url, temp_dir)
        if not local_input_video_path or not os.path.exists(local_input_video_path):
            raise Exception(f"Failed to download source video from {source_file_path_url}")
        logger.info(f"Original video downloaded to local path: {local_input_video_path}")
        send_callback_status(callback_url, target_video_id, "Download_Completed", "Original video downloaded successfully.")

        # 2. Extract basic video metadata
        send_callback_status(callback_url, target_video_id, "AnalyzingVideo", "Extracting video metadata (duration, dimensions).")
        extracted_video_metadata = extract_video_metadata(local_input_video_path)
        logger.info(f"Video metadata extracted: {extracted_video_metadata}")
        send_callback_status(callback_url, target_video_id, "VideoAnalysis_Completed", "Video metadata extraction complete.", video_metadata=extracted_video_metadata)

        # 3. Re-extract background audio and speaker samples if voice cloning is enabled
        if audio_option == 3: # If voice cloning is desired
            send_callback_status(callback_url, target_video_id, "ExtractingAudio", "Extracting background audio and speaker samples from original video.")
            audio_path_temp = os.path.join(temp_dir, "audio_for_extraction.wav")
            video_clip_temp = VideoFileClip(local_input_video_path)
            audio_clip_temp = video_clip_temp.audio
            audio_clip_temp.write_audiofile(audio_path_temp, logger=None)

            background_audio_path = _extract_background_audio(audio_path_temp, temp_dir)
            speaker_sample_paths = _extract_speaker_samples(translated_subtitles_json_raw, audio_clip_temp, temp_dir) # Use raw JSON for segments for samples

            video_clip_temp.close()
            audio_clip_temp.close()
            if os.path.exists(audio_path_temp):
                os.remove(audio_path_temp)
            logger.info("Background audio and speaker samples extraction complete for update.")
            send_callback_status(callback_url, target_video_id, "AudioExtraction_Completed", "Background audio and speaker samples extracted for update.")
        else:
            logger.info("Voice cloning not enabled. Skipping background audio and speaker sample extraction.")


        # 4. Calculate speech pacing for temporal alignment (NEW STEP/RENAMED)
        send_callback_status(callback_url, target_video_id, "PacingCalculation", "Calculating optimal speech pacing and durations.")
        # Ensure source_language_from_payload is passed as it's not detected in this flow
        translated_json_with_pacing = calculate_speech_pacing_and_durations(translated_subtitles_json_raw, source_language_from_payload, target_language)
        logger.info("Speech pacing calculation complete for update.")

        # 5. Generate voiceover/dubbing and combine with video using provided JSON
        send_callback_status(callback_url, target_video_id, "Dubbing", "Generating voiceover/subtitles from updated translation and combining video.")
        local_output_video_name = f'reprocessed_{target_video_id}_{uuid.uuid4()}.mp4'
        local_output_video_path = os.path.join(temp_dir, local_output_video_name)

        final_output_video_path, add_voiceover_errors = add_transcript_voiceover(
            local_input_video_path,
            translated_json_with_pacing,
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
            logger.warning(f"Warnings/errors during voiceover/subtitle embedding for update: {'; '.join(add_voiceover_errors)}")
        
        logger.info(f"Video combining and voiceover/subtitle embedding completed for update.")
        send_callback_status(callback_url, target_video_id, "Dubbing_Completed", "Voiceover from updated translation complete.")

        # 6. Upload processed video back to Blob Storage
        send_callback_status(callback_url, target_video_id, "Uploading", "Uploading re-dubbed video to storage.")
        processed_video_url = upload_blob(final_output_video_path, target_video_id)
        if not processed_video_url:
            raise Exception("Failed to upload re-dubbed video to blob storage.")
        logger.info(f"Re-dubbed video uploaded to: {processed_video_url}")
        send_callback_status(callback_url, target_video_id, "Upload_Completed", "Re-dubbed video uploaded successfully.")

        # 7. Final Success Callback
        final_message = "Video re-dubbing completed successfully."
        if add_voiceover_errors:
            final_message += " (with some warnings during voiceover/subtitles)."

        send_callback_status(
            callback_url, target_video_id, "Completed", final_message,
            processed_video_url=processed_video_url, translated_json=translated_json_with_pacing,
            core_ai_version=core_ai_version, function_app_version=function_app_version,
            video_metadata=extracted_video_metadata,
            source_language=source_language_from_payload # Pass from payload, not detected here
        )

    except Exception as e:
        error_details = f"Re-dubbing failed: {str(e)}"
        logger.error(f"Error during update_translation_orchestrator for video {target_video_id}: {error_details}", exc_info=True)
        send_callback_status(
            callback_url, target_video_id, "Failed", "Video re-dubbing failed.",
            error_details=error_details,
            core_ai_version=core_ai_version, function_app_version=function_app_version
        )
        raise
    finally:
        if temp_dir:
            cleanup_temp_dir(temp_dir)
            logger.info(f"Cleaned up temporary resources for video {target_video_id}.")