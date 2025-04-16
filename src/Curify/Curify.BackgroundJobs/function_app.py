import json
import logging
import azure.functions as func
from blob_utils.server_client import *
from entities.db_context import *
from core import *

app = func.FunctionApp() 

@app.function_name(name="TranslateQueueFunc")
@app.queue_trigger(arg_name="msg", queue_name="translatequeue",
                   connection="AzureWebJobsStorage")  # Queue trigger
def TranslateQueueFunc(msg: func.QueueMessage) -> None:
    video = msg.get_json()
    logging.info('Python queue TranslateQueueFunc function processed a queue item: %s',
                 video)
    source_id = video.get('SourceId')
    target_language = video.get('TargetLanguage')
    voice_convert = video.get('IsVoiceConvert')
    family_id = video.get('FamilyId')
    source_file_path = video.get('SourceFilePath')
    target_id = video.get('TargetId')
    file_name = video.get('FileName')
    file_path = download_blob(family_id, source_id, source_file_path)
    subtitles, generated_video_path = upload_and_manage(file_path, target_language, target_id, family_id, file_name, voice_convert)
    with get_session() as session:
        new_file_name = upload_blob(generated_video_path)
        source_subtitles, target_subtitles = split_subtitles(source_id, target_id, subtitles)
        insert_subtitles(target_subtitles, session)
        update_subtitles(source_id, source_subtitles, session)
        update_video(target_id, new_file_name, session) 
        session.close() 