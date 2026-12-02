import hashlib
import json
import pandas as pd
import re

import requests
from core.log import logger
from integration import openapi

# Function to check if content is Simplified Chinese
def is_simplified(text):
    simplified_range = re.compile('[\u4e00-\u9fff]')  # Han characters in general
    simplified_characters = [char for char in text if simplified_range.match(char)]
    return len(simplified_characters) > len(text) * 0.5  # Threshold of 50% to be considered simplified

# Function to choose the appropriate font for the content
def choose_font_for_content(content):
    return 'NotoSansSC' if is_simplified(content) else 'NotoSansTC'

def convert_to_listed_json(input_string):
    """
    Converts a string to a listed JSON object.
    
    Parameters:
        input_string (str): The JSON-like string to be converted.
    
    Returns:
        list: A JSON object parsed into a Python list of dictionaries.
    """
    try:
        # Parse the string into a Python object
        trimmed_string = input_string[input_string.index('['):input_string.rindex(']') + 1]

        json_object = json.loads(trimmed_string)
        return json_object
    except json.JSONDecodeError as e:
        return None
    return None
    #raise ValueError(f"Invalid JSON format: {e}")

def validate_and_extract_json(json_string):
    """
    Validates the JSON string, extracts fields with possible variants using fuzzy matching.
    
    Args:
    - json_string (str): The JSON string to validate and extract from.
    - field_names (list): List of field names to extract, with possible variants.
    
    Returns:
    - dict: Extracted values with the best matched field names.
    """
    # Try to parse the JSON string
    trimmed_string = json_string[json_string.index('{'):json_string.rindex('}') + 1]
    try:
        parsed_json = json.loads(trimmed_string)
        return parsed_json
    except json.JSONDecodeError as e:
        return None

    # {"error": "Parsed JSON is not a dictionary."}
    return None

def json_to_pandas(dat_json, dat_schema = {'name':"", 'description':""}):
    dat_df = pd.DataFrame([dat_schema])
    try:
        dat_df = pd.DataFrame(dat_json)

    except Exception as e:
        dat_df = pd.DataFrame([dat_schema])
    # ValueError(f"Failed to parse LLM output as JSON: {e}\nOutput: {res}")
    return dat_df

def df_to_string(df, empty_message = ''):
    """
    Converts a DataFrame to a string if it is not empty. 
    If the DataFrame is empty, returns an empty string.
    
    Parameters:
        ideas_df (pd.DataFrame): The DataFrame to be converted.
    
    Returns:
        str: A string representation of the DataFrame or an empty string.
    """
    if df.empty:
        return empty_message
    else:
        return df.to_string(index=False)
    
def generate_task_hash(task_description):
    try:
        # Ensure task_description is a string
        if not isinstance(task_description, str):
            logger.warning("task_description is not a string, attempting conversion.")
            task_description = str(task_description)
        
        # Safely encode with UTF-8 and ignore errors
        encoded_description = task_description.encode("utf-8", errors="ignore")
        task_hash = hashlib.md5(encoded_description).hexdigest()

        logger.debug(f"Generated task hash: {task_hash}")
        return task_hash
    except Exception as e:
        # Log any unexpected issues
        logger.error(f"Error generating task hash: {e}", exc_info=True)
        return 'output'

# Mock Integration Functions
def integrate_todoist():
    return "✅ Successfully connected to Todoist!"

def integrate_evernote():
    return "✅ Successfully connected to Evernote!"

def integrate_calendar():
    return "✅ Successfully connected to Google Calendar!"

def load_svg_with_size(file_path, width="600px", height="400px"):
    # Read the SVG content from the file
    with open(file_path, "r", encoding="utf-8") as file:
        svg_content = file.read()
    
    # Add inline styles to control width and height
    styled_svg = f"""
    <div style="width: {width}; height: {height}; overflow: auto;">
        {svg_content}
    </div>
    """
    return styled_svg

def extract_ideas(context, text):
    """
    Extract project ideas from text, with or without a context, and return in JSON format.

    Parameters:
        context (str): Context of the extraction. Can be empty.
        text (str): Text to extract ideas from.

    Returns:
        list: A list of ideas, each represented as a dictionary with name and description.
    """
    if context:
        # Template when context is provided
        prompt = (
            f"You are working in the context of {context}. "
            "Please extract the ongoing projects with project name and description."
            "Please only the listed JSON as output string."
            f"Ongoing projects: {text}"
        )
    else:
        # Template when context is not provided
        prompt = (
            "Given the following information about the user."
            "Please extract the ongoing projects with project name and description."
            "Please only the listed JSON as output string."
            f"Ongoing projects: {text}"
        )

    # return the raw string
    return openapi.call_openai_api(prompt)

# Button Action: Fetch State
def fetch_updated_state():
    response = requests.get("http://localhost:5000/state")
    state = response.json()
    """Fetch the updated shared state from FastAPI."""
    return pd.DataFrame(state["project_desc_table"]), state["task_analysis_txt"], pd.DataFrame(state["execution_status"]), state["execution_results"]