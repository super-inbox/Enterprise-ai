import os
import logging
import uuid
import shutil

logger = logging.getLogger(__name__)

def get_temp_dir() -> str:
    """Creates and returns a path to a unique temporary directory for the current processing."""
    # Using /tmp is standard for Azure Functions temporary storage
    temp_dir = os.path.join("/tmp", str(uuid.uuid4()))
    os.makedirs(temp_dir, exist_ok=True)
    logger.debug(f"Created temporary directory: {temp_dir}")
    return temp_dir

def cleanup_temp_dir(temp_dir: str) -> None:
    """Removes the temporary directory and its contents."""
    if os.path.exists(temp_dir):
        try:
            shutil.rmtree(temp_dir)
            logger.debug(f"Cleaned up temporary directory: {temp_dir}")
        except OSError as e:
            logger.error(f"Error removing temporary directory {temp_dir}: {e}", exc_info=True)