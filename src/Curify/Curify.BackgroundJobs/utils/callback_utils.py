import os
import logging
import requests
import datetime
import json

logger = logging.getLogger(__name__)

PROCESSING_CALLBACK_SECRET = os.environ.get("PROCESSING_CALLBACK_SECRET")


def send_callback_status(
    callback_url: str,
    video_id: int,
    status: str,
    message: str,
    processed_video_url: str = None,
    error_details: str = None,
    translated_json: dict = None,
    core_ai_version: str = None,      # NEW optional parameter
    function_app_version: str = None  # NEW optional parameter
) -> None:
    """
    Sends a status update message back to the C# API.
    Includes an optional 'translatedJson' payload and version information.
    """
    if not callback_url:
        logger.warning(f"No callback URL provided for video {video_id}. Status update not sent.")
        return

    payload = {
        "videoId": video_id,
        "status": status,
        "message": message,
        "processedVideoUrl": processed_video_url,
        "errorMessage": error_details,
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z"
    }

    if translated_json is not None:
        payload["translatedSubtitlesJson"] = translated_json
    
    # NEW: Add version information to the payload
    if core_ai_version is not None:
        payload["coreAIVersion"] = core_ai_version
    if function_app_version is not None:
        payload["functionAppVersion"] = function_app_version

    headers = {"Content-Type": "application/json"}
    if PROCESSING_CALLBACK_SECRET:
        headers["X-Callback-Secret"] = PROCESSING_CALLBACK_SECRET

    log_message = f"Sending callback '{status}' for video {video_id} to API: {callback_url}"
    if core_ai_version or function_app_version:
        log_message += f" (Core AI: {core_ai_version}, Function App: {function_app_version})"
    logger.info(log_message)

    try:
        response = requests.post(callback_url, json=payload, headers=headers, timeout=60)
        response.raise_for_status()
        logger.info(f"Callback successful for video {video_id}. API responded with: {response.status_code}")
    except requests.exceptions.RequestException as req_ex:
        logger.error(f"Callback failed for video {video_id} with status '{status}': {req_ex}", exc_info=True)
    except Exception as e:
        logger.error(f"Unexpected error during callback for video {video_id}: {e}", exc_info=True)