import os
import logging
import uuid
import time # For simulating network latency

from azure.storage.blob import BlobServiceClient, ContainerClient
from azure.core.exceptions import ResourceNotFoundError

logger = logging.getLogger(__name__)

# --- Configuration (Read from Environment Variables) ---
# IMPORTANT: Ensure these environment variables are set in your Azure Function App settings
# or in local.settings.json for local development.
AZURE_STORAGE_CONNECTION_STRING = os.environ.get("AZURE_STORAGE_CONNECTION_STRING")
BLOB_CONTAINER_NAME = os.environ.get("BLOB_CONTAINER_NAME", "processed-videos") # Default container name

# --- Global Blob Service Client Initialization ---
# Initialize clients once globally for efficiency.
# This client is thread-safe and can be reused.
try:
    if not AZURE_STORAGE_CONNECTION_STRING:
        raise ValueError("AZURE_STORAGE_CONNECTION_STRING environment variable is not set.")
    
    blob_service_client: BlobServiceClient = BlobServiceClient.from_connection_string(AZURE_STORAGE_CONNECTION_STRING)
    container_client: ContainerClient = blob_service_client.get_container_client(BLOB_CONTAINER_NAME)

    # Check if container exists and create it if not (idempotent operation)
    if not container_client.exists():
        logger.info(f"Blob container '{BLOB_CONTAINER_NAME}' does not exist. Attempting to create it.")
        container_client.create_container()
        logger.info(f"Successfully created blob container: '{BLOB_CONTAINER_NAME}'")
    else:
        logger.info(f"Blob container '{BLOB_CONTAINER_NAME}' already exists.")

except ValueError as ve:
    logger.error(f"Configuration error for Blob Storage: {ve}")
    # In a real app, you might want to raise this or handle a fallback.
    # For now, we'll let subsequent calls fail clearly.
    blob_service_client = None
    container_client = None
except Exception as e:
    logger.error(f"Error initializing Blob Storage client: {e}", exc_info=True)
    blob_service_client = None
    container_client = None


def download_blob(source_blob_url: str, local_temp_dir: str) -> str:
    """
    Downloads a blob from a given URL (can be SAS URL or full public URL)
    to a local temporary file within the provided directory.
    Returns the local path to the downloaded file.
    """
    if not container_client:
        raise RuntimeError("Blob storage container client not initialized.")

    logger.info(f"Attempting to download blob from URL: '{source_blob_url}' to '{local_temp_dir}'")
    
    # Parse blob name from URL for local file naming, handling SAS tokens
    # e.g., "https://account.blob.core.windows.net/container/path/to/file.mp4?sas_token"
    # will extract "file.mp4" or "path/to/file.mp4"
    from urllib.parse import urlparse, unquote
    parsed_url = urlparse(source_blob_url)
    # The path part of the URL (e.g., /container/blob/name)
    path_segments = parsed_url.path.strip('/').split('/')
    
    if len(path_segments) < 2:
        # Assuming URL format is /container_name/blob_name
        raise ValueError(f"Invalid source_blob_url format: {source_blob_url}. Expected at least container/blob_name.")
    
    # The actual blob name within the container is everything after the container name
    blob_name_in_storage = '/'.join(path_segments[1:])
    
    # Use only the final segment for the local filename to avoid deep folder structures locally
    local_file_name = unquote(os.path.basename(blob_name_in_storage))
    
    if not local_file_name: # Fallback if parsing fails
        local_file_name = f"downloaded_file_{uuid.uuid4()}"

    local_file_path = os.path.join(local_temp_dir, local_file_name)

    try:
        # For SAS URLs or public URLs, you might use BlobClient.from_blob_url
        # Or, if you know the blob name and container:
        # blob_client = container_client.get_blob_client(blob=blob_name_in_storage)
        
        # A more generic way to get a blob client if the URL is a full SAS URL
        blob_client = blob_service_client.get_blob_client(source_blob_url)

        with open(file=local_file_path, mode="wb") as download_file:
            download_stream = blob_client.download_blob()
            download_file.write(download_stream.readall())
        
        logger.info(f"Blob downloaded successfully to: {local_file_path}")
        return local_file_path
    except ResourceNotFoundError:
        logger.error(f"Blob not found at URL: {source_blob_url}")
        raise FileNotFoundError(f"Blob not found: {source_blob_url}")
    except Exception as e:
        logger.error(f"Error downloading blob '{source_blob_url}': {e}", exc_info=True)
        raise # Re-raise to be handled by the orchestrator


def upload_blob(local_file_path: str, target_video_id: int) -> str:
    """
    Uploads a local file to the configured Azure Blob Storage container.
    The blob name will be structured as '{target_video_id}/{uuid}_processed.mp4'.
    Returns the full URL of the uploaded blob.
    """
    if not container_client:
        raise RuntimeError("Blob storage container client not initialized.")

    logger.info(f"Attempting to upload file '{local_file_path}' for video {target_video_id} to container '{BLOB_CONTAINER_NAME}'")
    
    # Generate a unique blob name for the processed video, organized by target_video_id
    # You might want to preserve the original file extension if it's not always .mp4
    file_extension = os.path.splitext(local_file_path)[1]
    blob_name = f'{target_video_id}/{uuid.uuid4()}_processed{file_extension}'

    try:
        blob_client = container_client.get_blob_client(blob=blob_name)
        with open(file=local_file_path, mode="rb") as data:
            blob_client.upload_blob(data, overwrite=True) # Overwrite if blob with same name exists

        blob_url = blob_client.url
        logger.info(f"Blob uploaded successfully to: {blob_url}")
        return blob_url
    except Exception as e:
        logger.error(f"Error uploading blob from '{local_file_path}': {e}", exc_info=True)
        raise # Re-raise to be handled by the orchestrator