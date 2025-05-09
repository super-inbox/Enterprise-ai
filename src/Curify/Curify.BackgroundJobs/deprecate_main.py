import logging
from typing import List
import uvicorn
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel

from blob_utils.server_client import *
from core import *
from entities.database import get_session
from entities.db_context import *

app = FastAPI()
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

def get_video_path(family_id, video_id):
    return os.path.join(CACHE_DIR, str(family_id), str(video_id))    

class VideoQueueMessage(BaseModel):
    SourceId: str
    FamilyId: str
    TargetId: str
    FileName: str
    SourceFilePath: str
    SourceLanguage: str
    IsVoiceConvert: bool
    TargetLanguage: str

class UpdateTranslateMessage(BaseModel):
    Id: int
    VideoId: str
    SegmentIndex: int
    StartTime: float
    EndTime: float
    Text: str

@app.post("/debug")
async def debug(request: VideoQueueMessage):
    print(request)

@app.post("/translate")
async def translate(
    message: VideoQueueMessage,
    background_tasks: BackgroundTasks
):
    logging.info(message)
    try:
        background_tasks.add_task(TranslateQueueFunc, message)
        
        return {
            "status": "Accepted",
            "message": "Message is being processed"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))  

@app.post("/update-translate")
async def update_translate(
    message: List[UpdateTranslateMessage],
    background_tasks: BackgroundTasks
):
    try:
        background_tasks.add_task(UpdateTranslateQueueFunc, message)
        
        return {
            "status": "Accepted",
            "message": "Message is being processed"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) 
    
async def TranslateQueueFunc(video: VideoQueueMessage):
    try:
        logging.info('Python queue TranslateQueueFunc function processed a queue item: %s',
                    video)
        source_id = video.SourceId
        target_language = video.TargetLanguage
        voice_convert = video.IsVoiceConvert
        family_id = video.FamilyId
        source_file_path = video.SourceFilePath
        target_id = video.TargetId
        file_name = video.FileName
        file_path = download_blob(family_id, source_id, source_file_path)
        subtitles, generated_video_path = upload_and_manage(file_path, target_language, target_id, family_id, file_name, voice_convert)
        with get_session() as session:
            new_file_name = upload_blob(generated_video_path)
            source_subtitles, target_subtitles = split_subtitles(source_id, target_id, subtitles)
            insert_subtitles(target_subtitles, session)
            update_subtitles(source_id, source_subtitles, session)
            update_video(target_id, new_file_name, session) 
    
    except Exception as e:
        logging.error(f"Error processing message: {str(e)}")
        raise

async def UpdateTranslateQueueFunc(subtitles: List[UpdateTranslateMessage]) -> None:
    try:
        logging.info('Python queue UpdateTranslateQueueFunc function processed a queue item: %s',
                    subtitles)
        video_id = subtitles[0].VideoId
        with get_session() as session:
            video = query_video(video_id, session)
            file_path = download_blob(video.FamilyId, video.Id, video.FilePath)
            generated_video_path = update_translations(file_path, subtitles, video.VideoName)
            new_file_name = upload_blob(generated_video_path)
            update_video(video_id, new_file_name, session)   
    except Exception as e:
        logging.error(f"Error processing message: {str(e)}")
        raise

if __name__ == '__main__':
    uvicorn.run('main:app', host='0.0.0.0', port=8000)