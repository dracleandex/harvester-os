import sys
import os

# Ensure Python can find our 'src' folder
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.base_scraper import BaseScraper
from src.extractors.simple_extractor import SimpleExtractor
from loguru import logger

def run_test():
    # 1. Initialize
    scraper = BaseScraper("http://quotes.toscrape.com")
    
    # 2. Fetch
    html = scraper.fetch_page("/page/1/")
    
    if html:
        # 3. Extract
        quotes = SimpleExtractor.extract_quotes(html)
        
        # 4. Results
        logger.success(f"✅ Successfully extracted {len(quotes)} quotes!")
        for i, q in enumerate(quotes, 1):
            print(f"{i}. \"{q['text'][:50]}...\" — {q['author']}")

if __name__ == "__main__":
    run_test()