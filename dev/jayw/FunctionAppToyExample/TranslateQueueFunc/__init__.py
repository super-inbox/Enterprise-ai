import logging
import azure.functions as func

def main(msg: func.QueueMessage) -> None:
    video = msg.get_json()
    logging.info(f"Received video translation job: {video}")
    # your processing logic here
