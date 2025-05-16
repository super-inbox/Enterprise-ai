# utils/video_metadata_utils.py
import logging
import os
import json
import subprocess

logger = logging.getLogger(__name__)

def extract_video_metadata(local_video_path: str) -> dict:
    """
    Extracts basic video metadata (duration, width, height, aspect ratio, frame rate)
    using ffprobe. Requires ffmpeg/ffprobe to be available in the environment.
    """
    if not os.path.exists(local_video_path):
        logger.error(f"Video file not found: {local_video_path}")
        raise FileNotFoundError(f"Video file not found for metadata extraction: {local_video_path}")

    # ffprobe command to get stream information in JSON format
    command = [
        'ffprobe',
        '-v', 'error',          # Suppress verbose output
        '-select_streams', 'v:0', # Select only the first video stream
        '-show_entries', 'stream=duration,width,height,display_aspect_ratio,avg_frame_rate,codec_name',
        '-of', 'json',          # Output in JSON format
        local_video_path
    ]

    try:
        result = subprocess.run(command, capture_output=True, text=True, check=True)
        metadata = json.loads(result.stdout)

        video_stream = metadata.get('streams', [])[0] if metadata.get('streams') else {}

        duration_seconds = float(video_stream.get('duration', 0))
        width = video_stream.get('width')
        height = video_stream.get('height')
        display_aspect_ratio = video_stream.get('display_aspect_ratio') # e.g., "16:9"
        codec_name = video_stream.get('codec_name')

        # Calculate numeric aspect ratio if possible
        aspect_ratio_numeric = None
        if display_aspect_ratio and ':' in display_aspect_ratio:
            try:
                num, den = map(int, display_aspect_ratio.split(':'))
                aspect_ratio_numeric = round(num / den, 4)
            except ValueError:
                pass # Fallback if aspect ratio is not numeric

        # Calculate frame rate if possible
        frame_rate = None
        if video_stream.get('avg_frame_rate') and '/' in video_stream['avg_frame_rate']:
            try:
                num, den = map(int, video_stream['avg_frame_rate'].split('/'))
                if den != 0:
                    frame_rate = round(num / den, 2)
            except ValueError:
                pass

        extracted_info = {
            "durationSeconds": duration_seconds,
            "width": width,
            "height": height,
            "displayAspectRatio": display_aspect_ratio,
            "aspectRatioNumeric": aspect_ratio_numeric,
            "frameRate": frame_rate,
            "videoCodec": codec_name
        }
        logger.info(f"Extracted video metadata for {os.path.basename(local_video_path)}: {extracted_info}")
        return extracted_info

    except FileNotFoundError:
        logger.error("ffprobe command not found. Ensure ffmpeg/ffprobe is installed and in PATH.")
        raise
    except subprocess.CalledProcessError as e:
        logger.error(f"ffprobe failed for {local_video_path}. Stderr: {e.stderr}", exc_info=True)
        raise RuntimeError(f"Failed to extract video metadata: {e.stderr}")
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse ffprobe JSON output for {local_video_path}: {e}", exc_info=True)
        raise RuntimeError(f"Invalid ffprobe output: {e}")
    except Exception as e:
        logger.error(f"An unexpected error occurred during metadata extraction: {e}", exc_info=True)
        raise