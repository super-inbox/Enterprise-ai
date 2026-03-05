import os
import argparse
import pandas as pd
import uvicorn
from fastapi import FastAPI, HTTPException, BackgroundTasks
from datetime import datetime
import asyncio
from typing import Optional
import logging
from pathlib import Path

# Import the existing RSS feed functionality
from .rss_fetch_feed import parse_rss_feed, save_images

app = FastAPI(title="RSS Feed Fetcher API")
logger = logging.getLogger(__name__)

# Configuration
DEFAULT_OUTPUT_DIR = "./data"
DEFAULT_TSV_PATH = "topic_websites_feed_url.tsv"

@app.get("/")
async def read_root():
    return {"status": "RSS Feed Fetcher API is running"}

@app.get("/fetch-feeds")
async def fetch_feeds(
    background_tasks: BackgroundTasks,
    output_suffix: Optional[str] = None,
    output_path: str = DEFAULT_OUTPUT_DIR,
    tsv_path: str = DEFAULT_TSV_PATH
):
    """
    Trigger fetching of RSS feeds
    
    Args:
        output_suffix: Suffix for output files (defaults to current timestamp)
        output_path: Directory to save output files
        tsv_path: Path to the TSV file containing feed URLs
    """
    if output_suffix is None:
        output_suffix = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Validate input file exists
    if not os.path.exists(tsv_path):
        raise HTTPException(status_code=400, detail=f"Input TSV file not found at: {os.path.abspath(tsv_path)}")
    
    # Ensure output directory exists
    os.makedirs(output_path, exist_ok=True)
    
    # Run in background
    background_tasks.add_task(
        fetch_feeds_task,
        output_suffix=output_suffix,
        output_path=output_path,
        tsv_path=tsv_path
    )
    
    return {
        "status": "started",
        "output_suffix": output_suffix,
        "output_path": os.path.abspath(output_path)
    }

def fetch_feeds_task(output_suffix: str, output_path: str, tsv_path: str):
    """Background task to fetch feeds and save results"""
    try:
        logger.info(f"Starting feed fetch with suffix: {output_suffix}")
        
        # Read the input TSV file
        topic_websites = pd.read_csv(tsv_path, sep='\t', encoding="latin_1")
        topic_websites = topic_websites.drop_duplicates(subset='feed_url')
        
        # Process feeds
        articles_list = [parse_rss_feed(url) for url in topic_websites['feed_url']]
        article_flattened = [item for sublist in articles_list for item in sublist]
        
        # Save results
        df = pd.DataFrame(article_flattened)
        df['dateTime'] = output_suffix
        
        output_csv = os.path.join(output_path, f"rss_crawled_data_{output_suffix}.csv")
        df.to_csv(output_csv, index=False)
        
        logger.info(f"Successfully saved feed data to {output_csv}")
        
    except Exception as e:
        logger.error(f"Error in fetch_feeds_task: {str(e)}", exc_info=True)
        raise

# Schedule daily execution
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

def schedule_daily_fetch():
    """Schedule the feed fetcher to run daily at midnight"""
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        fetch_feeds_task,
        trigger=CronTrigger(hour=0, minute=0),  # Run daily at midnight
        args=[datetime.now().strftime("%Y%m%d"), DEFAULT_OUTPUT_DIR, DEFAULT_TSV_PATH],
        name="daily_feed_fetch"
    )
    scheduler.start()
    logger.info("Scheduled daily feed fetch at midnight UTC")

# Start the scheduler when the app starts
@app.on_event("startup")
async def startup_event():
    # Uncomment the line below to enable daily scheduling
    # schedule_daily_fetch()
    pass

if __name__ == "__main__":
    # For local development
    uvicorn.run(
        "rss_feed_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
