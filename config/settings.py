# config/settings.py
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Scraping Constraints
MIN_DELAY = 1.0  # Seconds
MAX_DELAY = 3.0
MAX_RETRIES = 3

# Paths
DATA_DIR = os.path.join(BASE_DIR, "data")
PROCESSED_DIR = os.path.join(DATA_DIR, "processed")
LOG_DIR = os.path.join(BASE_DIR, "logs")

# Target
BASE_URL = "http://books.toscrape.com/"