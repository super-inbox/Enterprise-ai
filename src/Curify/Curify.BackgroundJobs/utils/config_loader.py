import json
import os
import logging

logger = logging.getLogger(__name__)

# Define the path to your config.json relative to this file
# Assuming config.json is in the parent directory of 'utils'
CONFIG_FILE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'config.json')

_config = None # Cache for the loaded configuration

def load_config():
    """
    Loads the configuration from config.json. Caches the result.
    Raises FileNotFoundError or JSONDecodeError on failure.
    """
    global _config
    if _config is not None:
        return _config

    if not os.path.exists(CONFIG_FILE_PATH):
        logger.critical(f"Configuration file not found at: {CONFIG_FILE_PATH}")
        raise FileNotFoundError(f"config.json not found. Please ensure it exists at {CONFIG_FILE_PATH}")

    try:
        with open(CONFIG_FILE_PATH, 'r') as f:
            _config = json.load(f)
        logger.info(f"Configuration loaded from {CONFIG_FILE_PATH}")
        return _config
    except json.JSONDecodeError as e:
        logger.critical(f"Error decoding JSON from config file {CONFIG_FILE_PATH}: {e}")
        raise
    except Exception as e:
        logger.critical(f"An unexpected error occurred while loading config file: {e}")
        raise

def get_config_value(key_path: str, default_value=None):
    """
    Retrieves a configuration value using a dot-separated key path (e.g., "api_keys.OPENAI_API_KEY").
    Prioritizes environment variables for API keys specified in config.json.
    """
    try:
        config = load_config()
    except Exception:
        # If config loading failed, we can't get any values from it.
        # Fallback to environment variables if applicable, or default_value.
        logger.error(f"Failed to load configuration. Attempting to get '{key_path}' from environment variable if applicable.")
        parts = key_path.split('.')
        if parts[0] == "api_keys" and len(parts) > 1:
            env_var_name = parts[1]
            env_value = os.environ.get(env_var_name)
            if env_value:
                return env_value
        return default_value # Return default if config not loaded and not an API key from env

    parts = key_path.split('.')
    current_value = config
    for part in parts:
        if isinstance(current_value, dict) and part in current_value:
            current_value = current_value[part]
        else:
            logger.warning(f"Config path '{key_path}' not found in config.json. Returning default value.")
            return default_value
    
    # Special handling for API keys: always prioritize environment variables
    # This assumes API keys are always under the "api_keys" top-level key
    if parts[0] == "api_keys":
        env_var_name = parts[1] # e.g., "OPENAI_API_KEY"
        env_value = os.environ.get(env_var_name)
        if env_value:
            # logger.debug(f"Using environment variable for {env_var_name}") # Uncomment for debugging
            return env_value
        elif current_value is not None: # Use value from config.json only if explicitly set (not null)
            logger.warning(f"Environment variable '{env_var_name}' not set. Using value from config.json (for local dev or if explicitly set in config.json).")
            return current_value
        else:
            logger.warning(f"Neither environment variable '{env_var_name}' nor config.json value found. Returning default '{default_value}'.")
            return default_value
    
    return current_value