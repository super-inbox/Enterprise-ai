#!/bin/bash

pip install git+https://github.com/openai/whisper.git 
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0