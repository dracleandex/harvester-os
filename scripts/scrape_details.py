import sys
import os
import argparse
import pandas as pd
from loguru import logger

# THE PATH FIX
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.base_scraper import BaseScraper
from src.extractors.detail_extractor import DetailExtractor
from src.storage.checkpoint_manager import CheckpointManager
from src.monitoring.data_validator import DataValidator
from src.strategies.breadth_first import BreadthFirstStrategy
from src.strategies.depth_first import DepthFirstStrategy

def main():
    parser = argparse.ArgumentParser(description="🚀 Concurrent Level 3 Harvester")
    parser.add_argument("--strategy", choices=["breadth", "depth"], default="breadth")
    parser.add_argument("--workers", type=int, default=5)
    args = parser.parse_args()

    # Init components
    scraper = BaseScraper("http://books.toscrape.com/")
    checkpoint = CheckpointManager()
    validator = DataValidator()
    extractor = DetailExtractor()

    # Load the CSV created by Level 2
    input_file = "data/processed/companies.csv"
    if not os.path.exists(input_file):
        logger.error(f"❌ {input_file} not found! Run scrape_listings.py first.")
        return

    df = pd.read_csv(input_file)
    items_to_process = df.to_dict('records')

    # Select Brain
    strategies = {"breadth": BreadthFirstStrategy(), "depth": DepthFirstStrategy()}
    selected_strategy = strategies[args.strategy]

    logger.info(f"🧬 Starting Level 3 | Mode: {args.strategy.upper()} | Threads: {args.workers}")

    try:
        results = selected_strategy.run(
            items=items_to_process,
            scraper=scraper,
            extractor=extractor,
            checkpoint=checkpoint,
            validator=validator,
            num_workers=args.workers
        )

        if results:
            final_df = pd.DataFrame(results)
            final_df.to_csv("data/processed/final_details.csv", index=False)
            logger.success(f"🏁 Saved {len(results)} items to final_details.csv")
    except Exception as e:
        logger.exception(f"💥 Failed: {e}")

if __name__ == "__main__":
    main()