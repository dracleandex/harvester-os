import requests
import csv
import os
import time
import random
from bs4 import BeautifulSoup
from loguru import logger

class ItemListingHarvester:
    def __init__(self):
        self.input_file = os.path.join("data", "raw", "categories.csv")
        self.output_file = os.path.join("data", "processed", "companies.csv")
        self.base_url = "http://books.toscrape.com/"
        self.all_items = []

    def load_queue(self):
        """Step 1: Load the Category URLs we found in Step 6."""
        if not os.path.exists(self.input_file):
            logger.error(f"❌ '{self.input_file}' not found. Run Step 6 first!")
            return []
        
        with open(self.input_file, mode="r", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def scrape_listing_page(self, category_name, url):
        """Step 2: Handle extraction and pagination within a category."""
        current_url = url
        
        while current_url:
            logger.info(f"📑 Processing {category_name} | {current_url}")
            try:
                response = requests.get(current_url, timeout=10)
                soup = BeautifulSoup(response.text, "html.parser")
                
                # Extract items
                items = soup.select("article.product_pod")
                for item in items:
                    title = item.h3.a["title"]
                    price = item.select_one(".price_color").text
                    # Clean up the relative URL
                    rel_url = item.h3.a["href"].replace("../../../", "catalogue/")
                    full_url = self.base_url + rel_url

                    self.all_items.append({
                        "category": category_name, # Tracking Parent
                        "item_name": title,
                        "price": price,
                        "url": full_url
                    })

                # Step 3: Check for Pagination (Next button)
                next_btn = soup.select_one("li.next a")
                if next_btn:
                    # Build next page URL
                    next_page_path = next_btn['href']
                    current_url = url.rsplit('/', 1)[0] + '/' + next_page_path
                    time.sleep(random.uniform(0.5, 1.2)) # Anti-ban delay
                else:
                    current_url = None # End of category

            except Exception as e:
                logger.error(f"❌ Error in {category_name}: {e}")
                break

    def run(self):
        queue = self.load_queue()
        logger.info(f"🚀 Starting Level 2 Harvester for {len(queue)} categories...")

        # For your first test, we'll do the first 5 categories
        # Remove '[:5]' to run the full site (1,000 items)
        for category in queue[:5]:
            self.scrape_listing_page(category['category_name'], category['url'])

        self.save_to_csv()

    def save_to_csv(self):
        os.makedirs(os.path.dirname(self.output_file), exist_ok=True)
        keys = ["category", "item_name", "price", "url"]
        with open(self.output_file, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(self.all_items)
        logger.success(f"💾 Saved {len(self.all_items)} items to {self.output_file}")

if __name__ == "__main__":
    harvester = ItemListingHarvester()
    harvester.run()