import sys
import os
import time
from loguru import logger

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.core.base_scraper import BaseScraper

def run_test():
    scraper = BaseScraper("http://quotes.toscrape.com")
    test_url = "/page/1/"

    logger.info("🚀 --- RUN #1: Network Request ---")
    start_1 = time.time()
    scraper.fetch_page(test_url, level=1)
    end_1 = time.time()
    logger.info(f"⏱️ Run 1 took: {end_1 - start_1:.4f} seconds")

    logger.info("🚀 --- RUN #2: Cache Request ---")
    start_2 = time.time()
    scraper.fetch_page(test_url, level=1)
    end_2 = time.time()
    logger.info(f"⏱️ Run 2 took: {end_2 - start_2:.4f} seconds")

    scraper.get_stats()

if __name__ == "__main__":
    run_test()