import requests
import os
import base64
import argparse
import pandas as pd
import re
import swifter
import time
import logging
import urllib.parse
import requests.packages.urllib3
from datetime import datetime
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from urllib3.exceptions import InsecureRequestWarning
from dateutil import parser

# Azure ML imports with try-except to make them optional
try:
    from azureml.core import Workspace, Dataset
    from azureml.data.dataset_factory import TabularDatasetFactory
    AZURE_ML_AVAILABLE = True
except ImportError:
    AZURE_ML_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("Azure ML SDK not available. Azure ML operations will be skipped.")

# Suppress only the single InsecureRequestWarning
requests.packages.urllib3.disable_warnings(category=InsecureRequestWarning)

# Common User-Agent string that mimics a browser
DEFAULT_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def validate_url(url):
    """Validate and normalize the URL."""
    if not url:
        return None
        
    # Add scheme if missing
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url.lstrip('/')
    
    try:
        parsed = urllib.parse.urlparse(url)
        if not parsed.netloc:
            return None
        return url
    except (ValueError, AttributeError):
        return None

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('rss_fetcher.log')
    ]
)
logger = logging.getLogger(__name__)

# Configure session with retry strategy
def create_session():
    """Create a requests session with retry strategy and headers."""
    session = requests.Session()
    
    # Configure retry strategy with exponential backoff
    retry_strategy = Retry(
        total=3,  # Number of retries
        backoff_factor=1,  # Exponential backoff factor
        status_forcelist=[429, 500, 502, 503, 504],  # Status codes to retry on
        allowed_methods=["GET"],
        respect_retry_after_header=True
    )
    
    # Mount the retry adapter
    adapter = HTTPAdapter(
        max_retries=retry_strategy,
        pool_connections=10,
        pool_maxsize=10
    )
    
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    
    # Set default headers
    session.headers.update(DEFAULT_HEADERS)
    
    return session

def parse_pubdate(pubdate_string):
    try:
        return parser.parse(pubdate_string)
    except Exception as e:
        logger.warning(f"Error parsing pubDate: {pubdate_string} - {str(e)}")
        return None

def get_summary_from_item(item):
    summary = item.description or getattr(item, 'summary', '') or getattr(item, 'content', '')
    if hasattr(summary, 'text'):
        return summary.text
    return str(summary) if summary else ''

def get_pubDate_from_item(item):
    pubdate = getattr(item, 'pubDate', None) or getattr(item, 'published', None) or getattr(item, 'updated', None)
    if pubdate:
        return {'pubDate': pubdate.text if hasattr(pubdate, 'text') else str(pubdate)}
    return {'pubDate': None}

def get_url_from_item(item):
    if not item:
        return None
    link = item.find('link')
    if not link:
        return None
    return link.get('href') or (link.string.strip() if link.string else None)

def process_feed(feed_url, session, timeout=30, max_retries=3):
    """Process a single RSS/Atom feed with enhanced error handling and retries."""
    if not feed_url:
        return []
    
    # Validate URL
    feed_url = validate_url(feed_url)
    if not feed_url:
        logger.error(f"Invalid feed URL: {feed_url}")
        return []
    
    last_error = None
    
    for attempt in range(max_retries):
        try:
            start_time = time.time()
            logger.info(f"Processing feed (attempt {attempt + 1}/{max_retries}): {feed_url}")
            
            # Add a small delay between retries
            if attempt > 0:
                backoff = 2 ** attempt  # Exponential backoff: 2, 4, 8, ... seconds
                logger.debug(f"Waiting {backoff} seconds before retry...")
                time.sleep(backoff)
            
            # Make the request with SSL verification disabled for problematic sites
            response = session.get(
                feed_url,
                timeout=timeout,
                verify=False,  # Disable SSL verification
                headers={
                    **DEFAULT_HEADERS,
                    'Accept': 'application/rss+xml, application/atom+xml, application/xml, text/xml, */*',
                    'Accept-Language': 'en-US,en;q=0.9',
                }
            )
            
            # Handle rate limiting (429) with retry-after header
            if response.status_code == 429:
                retry_after = response.headers.get('Retry-After')
                if retry_after and attempt < max_retries - 1:
                    try:
                        wait_time = int(retry_after) + 1
                        logger.warning(f"Rate limited. Waiting {wait_time} seconds as suggested by server...")
                        time.sleep(wait_time)
                        continue
                    except (ValueError, TypeError):
                        pass  # If Retry-After is not a number, continue with normal retry
                
                response.raise_for_status()  # Will raise HTTPError for 429
            
            # Handle other error status codes
            response.raise_for_status()
            
            # Parse the feed content
            soup = BeautifulSoup(response.content, 'xml')
            articles = []
            item_tags = ['item', 'entry']
            media_tags = ['enclosure', 'media:thumbnail', 'media:content']

            for item_tag in item_tags:
                for item in soup.find_all(item_tag):
                    try:
                        link = get_url_from_item(item)
                        summary = get_summary_from_item(item)
                        
                        article = {
                            'title': item.title.text if item.title else 'No Title',
                            'link': link,
                            'summary': summary,
                            'images': [],
                            'source_feed': feed_url,
                            'processing_time': time.time() - start_time
                        }
                        
                        pub_date = get_pubDate_from_item(item)
                        article.update(pub_date)

                        # Process media
                        for tag in media_tags:
                            for media in item.find_all(tag):
                                try:
                                    if _is_image_media(media, tag):
                                        _process_media(media, article)
                                except Exception as e:
                                    logger.warning(f"Error processing media in {feed_url}: {str(e)}")

                        articles.append(article)
                    except Exception as e:
                        logger.error(f"Error processing item in {feed_url}: {str(e)}")
                        continue

            logger.info(f"Processed {len(articles)} articles from {feed_url} in {time.time() - start_time:.2f}s")
            return articles

        except requests.exceptions.SSLError as e:
            last_error = f"SSL Error: {str(e)}"
            logger.warning(f"SSL verification failed for {feed_url}, retrying without verification...")
            if attempt == max_retries - 1:  # Last attempt
                logger.error(f"Failed to process feed {feed_url} after {max_retries} attempts: {last_error}")
                return []
                
        except requests.exceptions.RequestException as e:
            last_error = str(e)
            if attempt == max_retries - 1:  # Last attempt
                logger.error(f"Failed to process feed {feed_url} after {max_retries} attempts: {last_error}")
                return []
                
    # If we get here, all retries failed
    logger.error(f"Failed to process feed {feed_url} after {max_retries} attempts. Last error: {last_error}")
    return []

def _is_image_media(media, tag):
    if tag == 'enclosure' and media.get('type', '').startswith('image/'):
        return True
    return tag in ['media:thumbnail', 'media:content'] and media.get('url')

def _process_media(media, article):
    image_url = media.get('url')
    if not image_url:
        return
        
    image_name = f"{base64.urlsafe_b64encode(image_url.encode()).decode().rstrip('=')}.jpg"
    article['images'].append({
        'url': image_url,
        'img_name': image_name[:250],  # Truncate if too long
        'description': media.get('description', ''),
        'width': media.get('width', ''),
        'height': media.get('height', ''),
        'length': media.get('length', '')
    })

def process_feeds_parallel(feed_urls, max_workers=5, timeout=30):
    """Process multiple feeds in parallel with connection pooling and rate limiting."""
    articles = []
    processed_urls = set()
    
    # Filter out duplicate URLs
    unique_urls = []
    for url in feed_urls:
        normalized_url = validate_url(url)
        if normalized_url and normalized_url not in processed_urls:
            unique_urls.append(normalized_url)
            processed_urls.add(normalized_url)
    
    logger.info(f"Processing {len(unique_urls)} unique feed URLs with {max_workers} workers")
    
    # Create a session for each worker
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Create a session for each worker
        sessions = [create_session() for _ in range(max_workers)]
        
        # Submit tasks
        future_to_url = {
            executor.submit(
                process_feed, 
                url, 
                sessions[i % len(sessions)],  # Distribute sessions among workers
                timeout
            ): url 
            for i, url in enumerate(unique_urls)
        }
        
        # Process results as they complete
        for future in as_completed(future_to_url):
            url = future_to_url[future]
            try:
                result = future.result()
                articles.extend(result)
                logger.info(f"Successfully processed {url}, got {len(result)} articles")
            except Exception as e:
                logger.error(f"Unexpected error processing {url}: {str(e)}", exc_info=True)
    
    logger.info(f"Processed {len(unique_urls)} feeds, collected {len(articles)} articles in total")
    return articles

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output_suffix', type=str, required=True)
    parser.add_argument('--crawled_path', type=str, required=True)
    parser.add_argument('--batch_size', type=int, default=50)
    parser.add_argument('--timeout', type=int, default=30)
    parser.add_argument('--max_workers', type=int, default=5)
    args = parser.parse_args()
    
    try:
        # Read input
        input_tsv_path = "topic_websites_feed_url.tsv"
        logger.info(f"Reading input from {os.path.abspath(input_tsv_path)}")
        
        topic_websites = pd.read_csv(input_tsv_path, sep='\t', encoding="latin_1")
        topic_websites = topic_websites.drop_duplicates(subset='feed_url')
        feed_urls = topic_websites['feed_url'].dropna().unique().tolist()
        
        # Process in batches
        all_articles = []
        for i in range(0, len(feed_urls), args.batch_size):
            batch = feed_urls[i:i + args.batch_size]
            logger.info(f"Processing batch {i//args.batch_size + 1}/{(len(feed_urls)-1)//args.batch_size + 1}")
            
            batch_articles = process_feeds_parallel(
                batch, 
                max_workers=args.max_workers,
                timeout=args.timeout
            )
            all_articles.extend(batch_articles)
            
            # Save progress after each batch
            if all_articles:
                df = pd.DataFrame(all_articles)
                try:
                    saved_paths = save_feed_results(
                        df=df,
                        output_dir=args.crawled_path,
                        prefix=f'rss_crawled_data_{args.output_suffix}'
                    )
                    logger.info(f"Saved {len(all_articles)} articles to {saved_paths['local_path']}")
                    logger.info(f"Output also saved to {saved_paths['outputs_path']}")
                except Exception as e:
                    logger.error(f"Error saving feed results: {str(e)}")
                    # Fallback to simple save if save_feed_results fails
                    output_path = os.path.join(args.crawled_path, f"rss_crawled_data_{args.output_suffix}.csv")
                    df.to_csv(output_path, index=False)
                    logger.info(f"Fallback: Saved {len(all_articles)} articles to {output_path}")
        
        logger.info("Processing completed successfully")
        
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        raise

def save_feed_results(df, output_dir='outputs', prefix='rss_crawled_data'):
    """
    Save the feed results to both local directory and Azure ML outputs.
    
    Args:
        df: DataFrame containing the feed data
        output_dir: Directory to save output files
        prefix: Prefix for the output filename
        
    Returns:
        dict: Dictionary containing paths to saved files
    """
    import os
    from datetime import datetime
    import pandas as pd
    import logging
    
    # Set up logging
    logger = logging.getLogger(__name__)
    
    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)
    
    # Create timestamped filename
    timestamp = datetime.now().strftime('%Y-%m-%dT%H')
    filename = f'{prefix}_{timestamp}.csv'
    
    # Save to local directory
    local_path = os.path.join('.', filename)
    try:
        df.to_csv(local_path, index=False)
        logger.info(f"Saved {len(df)} articles to {local_path}")
    except Exception as e:
        logger.error(f"Error saving to {local_path}: {str(e)}")
        return None
    
    # Save to outputs directory (for Azure ML tracking)
    outputs_path = os.path.join(output_dir, filename)
    try:
        df.to_csv(outputs_path, index=False)
        logger.info(f"Saved {len(df)} articles to {outputs_path}")
        
        # Register dataset in Azure ML if available
        if AZURE_ML_AVAILABLE and os.environ.get('AZUREML_RUN_ID'):
            try:
                # Get the default workspace
                ws = Workspace.get(
                    subscription_id=os.environ.get('SUBSCRIPTION_ID'),
                    resource_group=os.environ.get('RESOURCE_GROUP'),
                    workspace_name=os.environ.get('WORKSPACE_NAME')
                )
                
                # Register the dataset
                datastore = ws.get_default_datastore()
                dataset = Dataset.Tabular.from_delimited_files(path=[(datastore, outputs_path)])
                
                # Create a unique name for the dataset
                dataset_name = f"{prefix}_{timestamp}"
                dataset = dataset.register(
                    workspace=ws,
                    name=dataset_name,
                    description=f"RSS feed data collected on {timestamp}",
                    create_new_version=True
                )
                logger.info(f"Registered dataset: {dataset_name}")
                
            except Exception as e:
                logger.warning(f"Could not register dataset in Azure ML: {str(e)}")
        
    except Exception as e:
        logger.error(f"Error saving to {outputs_path}: {str(e)}")
    
    return {
        'local_path': local_path,
        'outputs_path': outputs_path
    }

def verify_files():
    """
    Verify the existence of output files and display their sizes.
    """
    print("📂 Current directory contents:")
    for f in sorted(os.listdir('.')):
        if f.endswith('.csv'):
            size_mb = os.path.getsize(f) / (1024 * 1024)
            print(f"- {f} ({size_mb:.2f} MB)")
    
    outputs_dir = 'outputs'
    if os.path.exists(outputs_dir):
        print(f"\n📂 {outputs_dir} directory contents:")
        for f in sorted(os.listdir(outputs_dir)):
            if f.endswith('.csv'):
                size_mb = os.path.getsize(os.path.join(outputs_dir, f)) / (1024 * 1024)
                print(f"- {f} ({size_mb:.2f} MB)")

if __name__ == '__main__':
    main()
