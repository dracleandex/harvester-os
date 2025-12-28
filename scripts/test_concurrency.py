import time
import sys
import os
import pandas as pd
from loguru import logger

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from scripts.scrape_details import run_concurrent_harvest

def test_speed():
    # 1. Setup - Use a subset of your data
    df = pd.read_csv("data/processed/companies.csv").head(10)
    
    logger.info("🏁 Starting Concurrency Race...")

    # TEST A: Current multi-threaded harvest
    start_time = time.time()
    run_concurrent_harvest() # This is the code we just wrote
    end_time = time.time()
    
    concurrent_duration = end_time - start_time
    logger.success(f"⚡ Concurrent run took: {concurrent_duration:.2f} seconds")

    # TEST B: Logic check (Simulated)
    # If sequential took ~1.5s per book, 10 books should take ~15s.
    # If your concurrent run took ~3-4s, you've succeeded!

if __name__ == "__main__":
    test_speed()