import json
from google.cloud import storage, exceptions  # Import exceptions for error handling
from core import actions
from google.cloud.exceptions import NotFound
from google.oauth2 import service_account
from datetime import timedelta
from core.config import settings
from core.log import logger
from schema import openapi, utils
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.lib import colors
from reportlab.pdfbase.ttfonts import TTFont
import pandas as pd

def save_to_google_storage(bucket_name, file_path, destination_blob_name, expiration_minutes = 1440):
    credentials_dict = json.loads(settings.GOOGLE_APPLICATION_CREDENTIALS)

    # Step 3: Use `service_account.Credentials.from_service_account_info` to authenticate directly with the JSON
    credentials = service_account.Credentials.from_service_account_info(credentials_dict)
    gcs_client = storage.Client(credentials=credentials, project=credentials.project_id)

    # Check if the bucket exists; if not, create it
    try:
        bucket = gcs_client.get_bucket(bucket_name)
    except NotFound:
        print(f"❌ Bucket '{bucket_name}' not found. Please check the bucket name.")
        bucket = gcs_client.create_bucket(bucket_name)
        print(f"✅ Bucket '{bucket_name}' created.")
    except Exception as e:
        print(f"❌ An unexpected error occurred: {e}")
        raise
    # Get a reference to the blob
    blob = bucket.blob(destination_blob_name)
    
    # Upload the file
    blob.upload_from_filename(file_path)
    
    # Generate a signed URL for the file
    signed_url = blob.generate_signed_url(
        version="v4",
        expiration=timedelta(minutes=expiration_minutes),
        method="GET"
    )
    print(f"✅ File uploaded to Google Cloud Storage. Signed URL: {signed_url}")
    return signed_url

# Function to generate and save a document using ReportLab
def generate_document(task_description, md_content, user_name='jayw', bucket_name='curify'):
    logger.debug("Starting to generate document")

    # Hash the task description to generate a unique filename
    task_hash = utils.generate_task_hash(task_description)

    # Truncate the hash if needed (64 characters is sufficient for uniqueness)
    max_hash_length = 64  # Adjust if needed
    truncated_hash = task_hash[:max_hash_length]

    # Generate PDF file locally
    local_filename = f"{truncated_hash}.pdf"  # Use the truncated hash as the local file name
    c = canvas.Canvas(local_filename, pagesize=letter)

    # Paths to the TTF fonts for Simplified and Traditional Chinese
    sc_font_path = './static/NotoSansSC-Regular.ttf'  # Path to Simplified Chinese font
    tc_font_path = './static/NotoSansTC-Regular.ttf'  # Path to Traditional Chinese font

    try:
        # Register the Simplified Chinese font
        sc_font = TTFont('NotoSansSC', sc_font_path)
        pdfmetrics.registerFont(sc_font)

        # Register the Traditional Chinese font
        tc_font = TTFont('NotoSansTC', tc_font_path)
        pdfmetrics.registerFont(tc_font)
        
        # Set default font (Simplified Chinese or Traditional Chinese depending on content)
        c.setFont('NotoSansSC', 12)
    except Exception as e:
        logger.error(f"Error loading font files: {e}")
        raise RuntimeError("Failed to load one or more fonts. Ensure the font files are accessible.")

    # Set initial Y position for drawing text
    y_position = 750  # Starting position for text

    # Process dictionary and render content
    for key, value in md_content.items():
        # Choose the font based on the key (header)
        c.setFont(utils.choose_font_for_content(key), 14)
        c.drawString(100, y_position, f"# {key}")
        y_position -= 20

        # Choose the font for the value
        c.setFont(utils.choose_font_for_content(str(value)), 12)

        # Add value
        if isinstance(value, list):  # Handle lists
            for item in value:
                c.drawString(100, y_position, f"- {item}")
                y_position -= 15
        else:  # Handle single strings
            c.drawString(100, y_position, value)
            y_position -= 15

        # Check if the page needs to be broken (if Y position is too low)
        if y_position < 100:
            c.showPage()  # Create a new page
            c.setFont('NotoSansSC', 12)  # Reset font
            y_position = 750  # Reset the Y position for the new page

    # Save the PDF
    c.save()

    # Organize files into user-specific folders
    destination_blob_name = f"{user_name}/{truncated_hash}.pdf"

    # Upload to Google Cloud Storage and get the public URL
    public_url = save_to_google_storage(bucket_name, local_filename, destination_blob_name)
    logger.debug("Finished generating document")
    return public_url

# Recursive Task Executor
def fn_process_task(project_desc_table, task_description, bucket_name='curify'):
    
    project_context = project_desc_table.to_string(index=False)
    task_analysis = fn_analyze_task(project_context, task_description)

    if task_analysis:
        execution_status = []
        execution_results = task_analysis.copy()
        execution_results['deliverables'] = ''

        def traverse(node, previous_output=None):
            if not node:  # If the node is None or invalid
                return  # Exit if the node is invalid

            # Check if there is a condition to evaluate
            if "check" in node:
                # Safely attempt to retrieve the value from execution_results
                if node["check"] in execution_results:
                    value = execution_results[node["check"]]  # Evaluate the check condition
                    traverse(node.get(value, node.get("default")), previous_output)
                else:
                    # Log an error and exit, but keep partial results
                    logger.error(f"Key '{node['check']}' not found in execution_results.")
                    return
        
            # If the node contains an action
            elif "action" in node:
                action_name = node["action"]
                input_key = node.get("input", 'task_topic')

                if input_key in execution_results.keys():
                    inputs = {input_key: execution_results[input_key]}
                else:
                    # Log an error and exit, but keep partial results
                    logger.error(f"Workflow action {action_name} input key {input_key} not in execution_results.")
                    return

                logger.debug(f"Executing: {action_name} with inputs: {inputs}")
                
                # Execute the action function
                action_func = settings.ACTION_MAP.get(action_name, actions.unsupported_task)
                try:
                    output = action_func(**inputs)
                except Exception as e:
                    # Handle action function failure
                    logger.error(f"Error executing action '{action_name}': {e}")
                    return

                # Store execution results or append to previous outputs
                execution_status.append({"action": action_name, "output": output})

                # Check if 'output' field exists in the node
                if 'output' in node:
                    # If 'output' exists, assign the output to execution_results with the key from node['output']
                    execution_results[node['output']] = output
                else:
                    # If 'output' does not exist, append the output to 'deliverables'
                    execution_results['deliverables'] += output
                
                # Traverse to the next node, if it exists
                if "next" in node and node["next"]:
                    traverse(node["next"], previous_output)

        try:
            traverse(settings.TASK_WORKFLOW_TREE["start"])
            execution_results['doc_url'] = generate_document(task_description, execution_results)
        except Exception as e:
            logger.error(f"Traverse Error: {e}")
        finally:
            # Always return partial results, even if an error occurs
            return task_analysis, pd.DataFrame(execution_status), execution_results
    else:
        logger.error("Empty task analysis.")
        return {}, pd.DataFrame(), {}
    
def fn_analyze_task(project_context, task_description):
    prompt = (
            f"You are working in the context of {project_context}. "
            f"Your task is to analyze the task: {task_description} "
            "Please analyze the following aspects: "
            "1) Determine which project this item belongs to. If the idea does not belong to any existing project, categorize it under 'Other'. "
            "2) Assess whether this idea can be treated as a concrete task. "
            "3) Evaluate whether a document can be generated as an intermediate result. "
            "4) Identify the appropriate category of the task. Possible categories are: 'Blogs/Papers', 'Tools', 'Brainstorming', 'Issues', and 'Others'. "
            "5) Extract the topic of the task. "
            "Please provide the output in JSON format using the structure below: "
            "{"
            "  \"description\": \"\", "
            "  \"project_association\": \"\", "
            "  \"is_task\": \"Yes/No\", "
            "  \"is_document\": \"Yes/No\", "
            "  \"task_category\": \"\", "
            "  \"task_topic\": \"\" "
            "}"
        )
    res_task_analysis = openapi.call_openai_api(prompt)

    try:
        json_task_analysis = utils.validate_and_extract_json(res_task_analysis)

        return json_task_analysis
    except ValueError as e:
        logger.debug("ValueError occurred: %s", str(e), exc_info=True)  # Log the exception details
        return None