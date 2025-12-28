import requests
import csv
import os
import time
import random
from bs4 import BeautifulSoup
from loguru import logger

class DetailHarvester:
    def __init__(self):
        self.input_file = os.path.join("data", "processed", "companies.csv")
        self.output_file = os.path.join("data", "processed", "details.csv")
        self.detailed_data = []

    def load_listing_queue(self):
        """Reads the 163 items we found in Step 7."""
        if not os.path.exists(self.input_file):
            logger.error(f"❌ {self.input_file} not found. Run Step 7 first!")
            return []
        with open(self.input_file, mode="r", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def scrape_detail_page(self, item_info):
        """Visits an individual book page and pulls technical specs."""
        url = item_info['url']
        logger.info(f"🔍 Deep Diving: {item_info['item_name'][:30]}...")
        
        try:
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.text, "html.parser")

            # 1. Extract Description (It's usually in a <p> after a specific <div>)
            desc_tag = soup.find("div", id="product_description")
            description = desc_tag.find_next("p").text if desc_tag else "N/A"

            # 2. Extract Specs from Table (UPC, Availability)
            # This is "Complex Extraction" because we look for table headers
            table = soup.find("table", class_="table-striped")
            specs = {}
            if table:
                for row in table.find_all("tr"):
                    header = row.find("th").text.strip()
                    value = row.find("td").text.strip()
                    specs[header] = value

            # 3. Combine everything
            self.detailed_data.append({
                "title": item_info['item_name'],
                "category": item_info['category'],
                "upc": specs.get("UPC", "N/A"),
                "availability": specs.get("Availability", "N/A"),
                "description": description[:200] + "..." # Truncated for CSV
            })

            # Random jitter to keep the server happy
            time.sleep(random.uniform(0.3, 0.7))

        except Exception as e:
            logger.error(f"❌ Failed on {url}: {e}")

    def run(self):
        queue = self.load_listing_queue()
        
        # We'll process the first 20 items to keep it fast
        # Remove '[:20]' to do all 163
        logger.info(f"🚀 Starting Level 3 Deep Dive for {len(queue[:20])} items...")

        for item in queue[:20]:
            self.scrape_detail_page(item)

        self.save_to_csv()

    def save_to_csv(self):
        os.makedirs(os.path.dirname(self.output_file), exist_ok=True)
        keys = ["title", "category", "upc", "availability", "description"]
        with open(self.output_file, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(self.detailed_data)
        logger.success(f"💾 LEVEL 3 COMPLETE: Saved detailed specs to {self.output_file}")

if __name__ == "__main__":
    harvester = DetailHarvester()
    harvester.run()