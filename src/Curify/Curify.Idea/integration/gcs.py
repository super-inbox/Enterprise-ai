import json
from google.cloud import storage  # Import exceptions for error handling
from google.cloud.exceptions import NotFound
from google.oauth2 import service_account
from datetime import timedelta
from core.config import settings
from core.log import logger
from integration import utils
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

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