import os
from blob_utils.config import *
from azure.storage.blob import BlobServiceClient

# blob_service_client = BlobServiceClient.from_connection_string(account_url_prod)
blob_service_client = BlobServiceClient.from_connection_string(account_url)
container_name = 'studiovideo'
container_client = blob_service_client.get_container_client(container_name)
if not container_client.exists:
    container_client = blob_service_client.create_container(container_name)

# Create a local directory to hold blob data
MAX_VERSIONS = 5
CACHE_DIR = "/tmp/video_cache"

# Check if it exists and create if not
# Using os.makedirs is slightly safer as it creates parent dirs if needed
# and doesn't error if the directory already exists by default (Python 3.2+)
# or you can use os.makedirs(CACHE_DIR, exist_ok=True)
if not os.path.exists(CACHE_DIR):
    try:
        os.makedirs(CACHE_DIR)
        print(f"Successfully created cache directory: {CACHE_DIR}") # Optional: for logging
    except OSError as e:
        # Log the error but maybe continue if cache is not absolutely critical?
        print(f"Error creating cache directory {CACHE_DIR}: {e}")

def download_blob(family_id, source_id, file_name):
    blob_client = container_client.get_blob_client(blob=file_name)
    video_dir = get_video_path(family_id, source_id)
    os.makedirs(video_dir, exist_ok=True)
    download_file_path = os.path.join(video_dir, file_name)
    if os.path.exists(download_file_path):
        return download_file_path
    
    with open(file=download_file_path, mode="wb") as download_file:
        download_stream = blob_client.download_blob()
        download_file.write(download_stream.readall())

    clean_old_versions(video_dir)    
    return download_file_path


def upload_blob(file_path):
    file_name = os.path.basename(file_path)
    blob_client = container_client.get_blob_client(blob=file_name)
    with open(file=file_path, mode="rb") as data:
        blob_client.upload_blob(data)
    return file_name


def get_video_path(family_id, video_id):
    return os.path.join(CACHE_DIR, str(family_id), str(video_id))     


def clean_old_versions(video_dir):
    files = sorted(os.listdir(video_dir), key=lambda f: os.path.getmtime(os.path.join(video_dir, f)))
    while len(files) > MAX_VERSIONS:
        old_file = os.path.join(video_dir, files.pop(0))
        os.remove(old_file)