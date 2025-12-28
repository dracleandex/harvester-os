import sys
import os
import pandas as pd
from tqdm import tqdm
from loguru import logger

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.base_scraper import BaseScraper
from src.extractors.detail_extractor import DetailExtractor
from src.storage.checkpoint_manager import CheckpointManager
from src.monitoring.data_validator import DataValidator
from src.monitoring.progress_monitor import ProgressMonitor

def run_stress_test():
    # 1. INITIALIZATION
    scraper = BaseScraper("http://books.toscrape.com/")
    checkpoint = CheckpointManager()
    validator = DataValidator()
    
    # Load listings
    try:
        df = pd.read_csv("data/processed/companies.csv")
        items = df.to_dict('records')
    except FileNotFoundError:
        logger.error("❌ Need companies.csv to test. Run Step 8 first!")
        return

    monitor = ProgressMonitor(len(items))
    results = []

    # 2. PROGRESS BAR SETUP (Step 12)
    pbar = tqdm(items[:50], desc="🧪 System Stress Test", unit="book")

    for item in pbar:
        url = item['item_url']
        
        # 3. CHECKPOINT TEST (Step 11)
        if checkpoint.is_completed(url):
            monitor.success_count += 1
            continue
            
        # 4. CACHE & NETWORK TEST (Step 10)
        html = scraper.fetch_page(url, level=3)
        
        if html:
            # 5. EXTRACTION & VALIDATION TEST (Step 13)
            details = DetailExtractor.extract_details(html)
            combined = {**item, **details}
            
            report = validator.validate_book(combined)
            combined['quality_score'] = report['quality_score']
            
            if report['is_valid']:
                results.append(combined)
                checkpoint.save_checkpoint(url, 3, len(items))
                monitor.success_count += 1
            else:
                monitor.error_count += 1
                logger.warning(f"🚩 Validation Failed: {item['item_name']} | Issues: {report['issues']}")
        
        # Update progress bar live
        pbar.set_postfix(monitor.get_stats(item['item_name']))

    logger.success(f"🏁 System Test Complete! Quality Score: {sum(r['quality_score'] for r in results)/len(results) if results else 0}%")

if __name__ == "__main__":
    run_stress_test()