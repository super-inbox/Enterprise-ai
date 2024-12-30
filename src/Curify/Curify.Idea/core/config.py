import json
import os
from core.actions import get_global_vars

# Load Reasoning Graph JSON File
def load_reasoning_json(filepath):
    """Load JSON file and return the dictionary."""
    with open(filepath, "r") as file:
        data = json.load(file)
    return data

# Load Action Map
def load_action_map(filepath):
    """Load action map JSON file and map strings to actual function objects."""
    with open(filepath, "r") as file:
        action_map_raw = json.load(file)
    # Map string names to actual functions using globals()    
    global_vars = get_global_vars()
    return {action: global_vars[func_name] for action, func_name in action_map_raw.items()}
    
class Settings:
    # Access the API keys and other configuration data
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
    # Access the API keys and other configuration data
    TODOIST_API_KEY = os.environ.get("TODOIST_API_KEY", "")
    EVERNOTE_API_TOKEN = os.environ.get("EVERNOTE_API_TOKEN", "")
    TWILLO_ACCOUNT_SID = os.environ.get("TWILLO_ACCOUNT_SID", "")
    TWILLO_AUTH_TOKEN = os.environ.get("TWILLO_AUTH_TOKEN", "")
    TWILLO_PHONE_NUMBER = os.environ.get("TWILLO_PHONE_NUMBER", "")
    GOOGLE_APPLICATION_CREDENTIALS = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS", "")
    PORT = int(os.getenv("PORT", 7860))  # Default to 7860 if PORT is not set
    DEBUG = bool(os.environ.get('DEBUG', True))
    HOST = os.environ.get('HOST', '0.0.0.0')
    # Access the API keys and other configuration data
    TASK_WORKFLOW_TREE = load_reasoning_json('./static/curify_ideas_reasoning.json')
    ACTION_MAP = load_action_map('./static/action_map.json')
    
settings = Settings()