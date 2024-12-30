import requests
from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse
from core.config import settings
from core.log import logger
from fastapi import HTTPException
from requests.auth import HTTPBasicAuth
from transformers import pipeline

twillo_client = Client(settings.TWILLO_ACCOUNT_SID, settings.TWILLO_AUTH_TOKEN)

# Initialize the Whisper pipeline
whisper_pipeline = pipeline("automatic-speech-recognition", model="openai/whisper-medium")

# project_description = 'work on a number of projects including curify (digest, ideas, careers, projects etc), and writing a book on LLM for recommendation system, educating my 3.5-year-old boy and working on a paper for LLM reasoning.'

# # convert_to_listed_json(extract_ideas('AI-powered tools for productivity', project_description))

# task_description = 'Build an interview bot for the curify digest project.'
# task_analysis, reasoning_path = generate_reasoning_path(project_description, task_description)

# steps = store_and_execute_task(task_description, reasoning_path)

def message_back(task_message, execution_status, doc_url, from_whatsapp):
    # Convert task steps to a simple numbered list
    task_steps_list = "\n".join(
        [f"{i + 1}. {step['action']} - {step.get('output', '')}" for i, step in enumerate(execution_status.to_dict(orient="records"))]
    )

    # Format the body message
    body_message = (
        f"*Task Message:*\n{task_message}\n\n"
        f"*Execution Status:*\n{task_steps_list}\n\n"
        f"*Doc URL:*\n{doc_url}\n\n"
    )

    # Send response back to WhatsApp
    try:
        twillo_client.messages.create(
            from_=settings.TWILLO_PHONE_NUMBER,
            to=from_whatsapp,
            body=body_message
        )
    except Exception as e:
        logger.error(f"Twilio Error: {e}")
        raise HTTPException(status_code=500, detail=f"Error sending WhatsApp message: {str(e)}")

    return {"status": "success"}

# Function to transcribe audio from a media URL
def transcribe_audio_from_media_url(media_url):
    try:
        media_response = requests.get(media_url, auth=HTTPBasicAuth(settings.TWILLO_ACCOUNT_SID, settings.TWILLO_AUTH_TOKEN))
        # Download the media file
        media_response.raise_for_status()
        audio_data = media_response.content

        # Save the audio data to a file for processing
        audio_file_path = "temp_audio_file.mp3"
        with open(audio_file_path, "wb") as audio_file:
            audio_file.write(audio_data)

        # Transcribe the audio using Whisper
        transcription = whisper_pipeline(audio_file_path, return_timestamps=True)
        logger.debug(f"Transcription: {transcription['text']}")
        return transcription["text"]

    except Exception as e:
        logger.error(f"An error occurred: {e}")
        return None