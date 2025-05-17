import json
import os
import logging

logger = logging.getLogger(__name__)

# Define the path to the version info JSON file
# Assumes version_info.json is at the project root,
# one level up from the 'utils' directory.
_VERSION_INFO_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'version_info.json'
)

_VERSION_INFO_CACHE = None # Simple cache to avoid re-reading the file constantly

def get_version_info() -> dict:
    """
    Reads and returns the version information from version_info.json.
    Caches the result after the first read.
    """
    global _VERSION_INFO_CACHE
    if _VERSION_INFO_CACHE:
        return _VERSION_INFO_CACHE

    if not os.path.exists(_VERSION_INFO_PATH):
        logger.error(f"Version info file not found at: {_VERSION_INFO_PATH}")
        # Return default/empty versions in case of file missing
        return {
            "core_ai_version": "unknown",
            "function_app_version": "unknown"
        }

    try:
        with open(_VERSION_INFO_PATH, 'r') as f:
            _VERSION_INFO_CACHE = json.load(f)
            logger.debug(f"Loaded version info: {_VERSION_INFO_CACHE}")
            return _VERSION_INFO_CACHE
    except json.JSONDecodeError as e:
        logger.error(f"Error decoding version_info.json: {e}", exc_info=True)
        return {
            "core_ai_version": "error",
            "function_app_version": "error"
        }
    except Exception as e:
        logger.error(f"Unexpected error reading version_info.json: {e}", exc_info=True)
        return {
            "core_ai_version": "error",
            "function_app_version": "error"
        }