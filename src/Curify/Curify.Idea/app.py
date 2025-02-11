#!/usr/bin/env python
# coding: utf-8

from core.config import settings
from core.endpoint.v1.studio_app import studio_demo
from core.endpoint.v1.whatsapp import app as whatsapp_app
import core.endpoint.v1.gradio_app as gradio 
import pandas as pd

import uvicorn

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
import gradio as gr

from db import db_context

# Initialize dataframes for the schema
ideas_df = pd.DataFrame(columns=["Idea ID", "Content", "Tags"])

trace.set_tracer_provider(TracerProvider())
otlpExporter = OTLPSpanExporter()
processor = BatchSpanProcessor(otlpExporter)
trace.get_tracer_provider().add_span_processor(processor)

gr.mount_gradio_app(whatsapp_app, gradio.demo, path="/gradio")

# Run the FastAPI server using uvicorn
if __name__ == "__main__":
    port = settings.PORT  # Default to 7860 if PORT is not set
    debug = settings.DEBUG
    host = settings.HOST
    db_context.create_db_and_tables()
    studio_demo.launch(share=True, server_port=5009)
    uvicorn.run(whatsapp_app, host=host, port=port)

    