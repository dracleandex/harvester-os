import requests
import time
import random
from loguru import logger
from src.utils.header_factory import HeaderFactory

class BaseScraper:
    def __init__(self, base_url, max_retries=3):
        self.base_url = base_url
        self.session = requests.Session()
        self.max_retries = max_retries

    def fetch_page(self, url, level=1):
        """Fetches HTML from a URL with automatic retries and header rotation."""
        for attempt in range(self.max_retries):
            try:
                logger.info(f"🌐 [FETCHING] Level {level} | {url} (Attempt {attempt + 1})...")
                
                # Rotate headers to avoid detection
                headers = HeaderFactory.get_headers()
                response = self.session.get(url, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    # Human-like delay
                    time.sleep(random.uniform(0.5, 1.5))
                    return response.text
                
                logger.warning(f"⚠️ Status {response.status_code} for {url}")
                
                # Retry on Server Errors (500+)
                if response.status_code >= 500:
                    time.sleep(2 ** attempt) # Exponential backoff
                    continue
                else:
                    # Don't retry on 404 (Not Found) or 403 (Forbidden)
                    break
                    
            except requests.RequestException as e:
                logger.error(f"❌ Connection error: {e}")
                time.sleep(2 ** attempt)
        
        return None