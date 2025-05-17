import json
import logging
import azure.functions as func

# Import the orchestrator and callback utility
from ..orchestrators.update_translation_orchestrator import update_translation_orchestrator
from ..utils.callback_utils import send_callback_status

logger = logging.getLogger(__name__)

def main(msg: func.QueueMessage) -> None:
    """
    Azure Function entry point for triggering an update/re-dub translation pipeline.
    Parses the message and delegates to the update_translation_orchestrator.
    """
    logger.info('Python queue trigger function (updateTranslationQueueFunc) processed a message.')

    video_data = None
    target_video_id = None
    callback_url = None

    try:
        video_data = msg.get_json()
        target_video_id = video_data.get('targetVideoId')
        callback_url = video_data.get('callbackUrl')

        logger.info(f"Received message for updating translation of video ID: {target_video_id}. Payload: {video_data}")

        # Basic validation for update payload
        if not video_data or not target_video_id or \
           not video_data.get('sourceFilePath') or not video_data.get('translatedSubtitlesJson') or \
           not video_data.get('targetLanguage') or not callback_url:
            missing_fields_msg = f"Invalid message: Missing essential fields for update translation. Payload: {video_data}"
            logger.error(missing_fields_msg)
            if target_video_id and callback_url:
                send_callback_status(callback_url, target_video_id, "Failed", "Invalid message format for update translation.", error_details=missing_fields_msg)
            return

        # Delegate to the update translation orchestrator
        update_translation_orchestrator(video_data)
        logger.info(f"Update translation for video {target_video_id} initiated/completed (orchestrator returned).")

    except ValueError as json_ex:
        logger.error(f"Invalid JSON in queue message for updateTranslationQueueFunc: {json_ex}", exc_info=True)
        raise # Re-raise to trigger Azure Functions error handling

    except Exception as main_ex:
        error_msg = f"Unhandled error in updateTranslationQueueFunc for video {target_video_id}: {str(main_ex)}"
        logger.error(error_msg, exc_info=True)
        if target_video_id and callback_url:
            send_callback_status(callback_url, target_video_id, "Failed", "An unhandled error occurred during update translation.", error_details=error_msg)
        raise # Re-raise for Azure Functions retry/poison queue handling