import requests
import csv
import os
from bs4 import BeautifulSoup
from loguru import logger

class CategoryDiscoverer:
    def __init__(self):
        # We use http instead of https to bypass common SSL/connection errors
        self.url = "http://books.toscrape.com/index.html"
        self.output_file = os.path.join("data", "raw", "categories.csv")
        self.categories = []

    def run(self):
        logger.info(f"📍 Level 1: Discovering categories at {self.url}")
        
        try:
            # Adding a User-Agent makes us look like a real browser
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(self.url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, "html.parser")

            # The CSS Selector for the sidebar links
            # We want the links inside the nested <ul> in the side_categories div
            category_links = soup.select(".side_categories > ul > li > ul > li > a")
            
            if not category_links:
                logger.warning("⚠️ No categories found. Checking alternative selector...")
                category_links = soup.select("aside .side_categories a")

            for link in category_links:
                name = link.text.strip()
                href = link['href']
                
                # Clean the URL: ensuring it is a full, valid link
                full_url = f"http://books.toscrape.com/{href}"
                
                self.categories.append({
                    "category_name": name,
                    "url": full_url
                })

            if self.categories:
                self.save_to_csv()
            else:
                logger.error("❌ Failed to find any category links on the page.")

        except Exception as e:
            logger.error(f"❌ Connection Error: {e}")
            logger.info("💡 Pro Tip: Try pinging books.toscrape.com in your terminal to check your connection.")

    def save_to_csv(self):
        os.makedirs(os.path.dirname(self.output_file), exist_ok=True)
        with open(self.output_file, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["category_name", "url"])
            writer.writeheader()
            writer.writerows(self.categories)
            
        logger.success(f"💾 DISCOVERY COMPLETE: {len(self.categories)} categories saved to {self.output_file}")

if __name__ == "__main__":
    discoverer = CategoryDiscoverer()
    discoverer.run()