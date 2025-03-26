# import logging
# import azure.functions as func
# from core import *
# from entities.db_context import *
# from blob_utils.server_client import *

# CACHE_DIR = "./video_cache"
# if not os.path.exists(CACHE_DIR):
#     os.mkdir(CACHE_DIR)

# def get_video_path(family_id, video_id):
#     return os.path.join(CACHE_DIR, str(family_id), str(video_id))     

# bp = func.Blueprint() 

# @bp.function_name(name="UpdateTranslateQueueFunc")
# @bp.queue_trigger(arg_name="msg", queue_name="updatetranslatequeue",
#                    connection="studiofunction_STORAGE")
# def UpdateTranslateQueueFunc(msg: func.QueueMessage) -> None:
#     subtitles = msg.get_json()
#     logging.info('Python queue UpdateTranslateQueueFunc function processed a queue item: %s',
#                  subtitles)
#     video_id = subtitles[0].get('VideoId')
#     with get_session() as session:
#         video = query_video(video_id, session)
#         file_path = download_blob(video.FamilyId, video.Id, video.FilePath)
#         generated_video_path = update_translations(file_path, subtitles, video.VideoName)
#         new_file_name = upload_blob(generated_video_path)
#         update_video(video_id, new_file_name, session)
#         session.close()
