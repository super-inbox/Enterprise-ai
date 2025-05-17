import json
import logging
import azure.functions as func

# Import the orchestrator and callback utility
from ..orchestrators.video_translation_orchestrator import video_translation_orchestrator
from ..utils.callback_utils import send_callback_status

logger = logging.getLogger(__name__)

# def main(msg: func.QueueMessage): # Use 'msg' as per your function.json
#     logger.info('Python queue trigger function processed a message.')

#     try:
#         # Attempt to decode the message, but keep it simple
#         message_body = msg.get_body().decode('utf-8')
#         logger.info(f"Received message: {message_body}")
#         # You can add a simple JSON parse here if you expect JSON:
#         # message_data = json.loads(message_body)
#         # logger.info(f"Parsed message data: {message_data}")
#     except Exception as e:
#         logger.error(f"Error decoding or processing message: {e}", exc_info=True)

#     logger.info('Function finished processing a message.')
#     # Do NOT return anything from a queue trigger main function

def main(msg: func.QueueMessage) -> None:
    """
    Azure Function entry point for triggering a full video translation pipeline.
    Parses the message and delegates to the video_translation_orchestrator.
    """
    logger.info('Python queue trigger function (translateQueueFunc) processed a message.')

    video_data = None
    target_video_id = None
    callback_url = None

    try:
        video_data = msg.get_json()
        target_video_id = video_data.get('targetVideoId') or video_data.get('sourceVideoId')
        callback_url = video_data.get('callbackUrl')

        logger.info(f"Received message for full translation of video ID: {target_video_id}. Payload: {video_data}")

        # Basic validation before starting orchestration
        if not video_data or not video_data.get('sourceVideoId') or \
           not video_data.get('sourceFilePath') or not video_data.get('targetLanguage') or \
           not callback_url:
            missing_fields_msg = f"Invalid message: Missing essential fields for full translation. Payload: {video_data}"
            logger.error(missing_fields_msg)
            if target_video_id and callback_url:
                send_callback_status(callback_url, target_video_id, "Failed", "Invalid message format for full translation.", error_details=missing_fields_msg)
            return

        # Delegate to the full video translation orchestrator
        video_translation_orchestrator(video_data)
        logger.info(f"Full video translation for video {target_video_id} initiated/completed (orchestrator returned).")

    except ValueError as json_ex:
        logger.error(f"Invalid JSON in queue message for translateQueueFunc: {json_ex}", exc_info=True)
        raise # Re-raise to trigger Azure Functions error handling

    except Exception as main_ex:
        error_msg = f"Unhandled error in translateQueueFunc for video {target_video_id}: {str(main_ex)}"
        logger.error(error_msg, exc_info=True)
        if target_video_id and callback_url:
            send_callback_status(callback_url, target_video_id, "Failed", "An unhandled error occurred during full translation.", error_details=error_msg)
        raise # Re-raise for Azure Functions retry/poison queue handling