#!/usr/bin/env python
# coding: utf-8

import logging
from core.config import settings
from core.log import logger
import os
import pandas as pd

from integration import twillo, utils
import gradio
import uvicorn
import fastapi
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

# Initialize dataframes for the schema
ideas_df = pd.DataFrame(columns=["Idea ID", "Content", "Tags"])

app = FastAPI()

@app.get("/state")
async def fetch_state():
    return gradio.shared_state

@app.route("/whatsapp-webhook/", methods=["POST"])
async def whatsapp_webhook(request: Request):
    form_data = await request.form()
    # Log the form data to debug
    print("Received data:", form_data)
    
    # Extract message and user information
    incoming_msg = form_data.get("Body", "").strip()
    from_number = form_data.get("From", "")
    media_url = form_data.get("MediaUrl0", "")
    media_type = form_data.get("MediaContentType0", "")

    # Initialize response variables
    transcription = None

    if media_type.startswith("audio"):
        # If the media is an audio or video file, process it
        try:
            transcription = twillo.transcribe_audio_from_media_url(media_url)
        except Exception as e:
            return JSONResponse(
                {"error": f"Failed to process voice input: {str(e)}"}, status_code=500
            )
    # Determine message content: use transcription if available, otherwise use text message
    processed_input = transcription if transcription else incoming_msg

    logger.debug(f"Processed input: {processed_input}")
    try:
        # Generate response
        project_desc_table, _ = utils.fetch_updated_state()
        if not project_desc_table.empty:
            task_analysis_txt, execution_status, execution_results = processor.fn_process_task(project_desc_table, processed_input)
            gradio.update_gradio_state(task_analysis_txt, execution_status, execution_results)
            
            doc_url = 'Fail to generate doc'
            if 'doc_url' in execution_results:
                doc_url = execution_results['doc_url']

            # Respond to the user on WhatsApp with the processed idea
            response = twillo.message_back(processed_input, execution_status, doc_url, from_number)
            logger.debug(response)

            return JSONResponse(content=str(response))
    except Exception as e:
        logger.error(f"Error during task processing: {e}")
        return {"error": str(e)}

logging.debug(f"FastAPI version: {fastapi.__version__}")

# Mount the Gradio ASGI app at "/gradio"
app.mount("/", gradio.gradio_asgi_app)

if os.path.exists(gradio.gradio_assets_path):
    # If assets exist, mount them
    app.mount("/assets", StaticFiles(directory=gradio.gradio_assets_path), name="assets")
else:
    logging.error(f"Gradio assets directory not found at: {gradio.gradio_assets_path}")

# # Redirect from the root endpoint to the Gradio app
# @app.get("/", response_class=RedirectResponse)
# async def index():
#     return {"message": "FastAPI is running. Visit /gradio for the Gradio interface."}

    # return RedirectResponse(url="/gradio", status_code=307)

trace.set_tracer_provider(TracerProvider())
otlpExporter = OTLPSpanExporter()
processor = BatchSpanProcessor(otlpExporter)
trace.get_tracer_provider().add_span_processor(processor)

# Run the FastAPI server using uvicorn
if __name__ == "__main__":
    port = settings.PORT  # Default to 7860 if PORT is not set
    debug = settings.DEBUG
    host = settings.HOST
    uvicorn.run(app, host=host, port=port)