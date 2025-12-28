import sys
import os
import pandas as pd
from loguru import logger
from tqdm import tqdm

# THE PATH FIX: Ensure we can find the 'src' folder
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.base_scraper import BaseScraper
from src.extractors.listing_extractor import ListingExtractor

def run_listing_harvest():
    # Initialize the scraper
    scraper = BaseScraper("http://books.toscrape.com/")
    
    # LOAD CATEGORIES: Try to load from Level 1, fallback to manual if file missing
    cat_file = "data/raw/categories.json"
    if os.path.exists(cat_file):
        logger.info(f"📂 Loading categories from {cat_file}")
        categories = pd.read_json(cat_file).to_dict('records')
    else:
        logger.warning("⚠️ categories.json not found. Using manual fallback list.")
        categories = [
            {"name": "Travel", "url": "catalogue/category/books/travel_2/index.html"},
            {"name": "Mystery", "url": "catalogue/category/books/mystery_3/index.html"},
            {"name": "Historical Fiction", "url": "catalogue/category/books/historical-fiction_4/index.html"},
            {"name": "Sequential Art", "url": "catalogue/category/books/sequential-art_5/index.html"}
        ]
    
    all_book_links = []
    logger.info(f"🚀 Level 2: Scanning {len(categories)} categories for book links...")
    
    for cat in tqdm(categories, desc="🕵️ Category Scanning"):
        # Fetch the HTML for the category page
        html = scraper.fetch_page(cat['url'], level=2)
        
        if html:
            # FIXED: Pass BOTH 'html' and 'category_name' to resolve the TypeError
            found_items = ListingExtractor.extract_items(html, category_name=cat['name'])
            
            for item in found_items:
                # We map the extracted data into our master list
                all_book_links.append({
                    "category_name": cat['name'],
                    "item_name": item.get('title', 'Unknown'),
                    "item_url": item.get('url')
                })
                
    # SAVE RESULTS: Create the CSV that Level 3 needs
    if all_book_links:
        df = pd.DataFrame(all_book_links)
        output_dir = "data/processed"
        os.makedirs(output_dir, exist_ok=True)
        output_path = f"{output_dir}/companies.csv"
        df.to_csv(output_path, index=False)
        logger.success(f"🏁 Level 2 Complete! Found {len(all_book_links)} books. Saved to {output_path}")
    else:
        logger.error("❌ No book links were found. Check your extractors or network connection.")

if __name__ == "__main__":
    run_listing_harvest()