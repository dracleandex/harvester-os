import requests
import csv
import os
import time
import random  # <--- The secret ingredient for "Human" behavior
from bs4 import BeautifulSoup
from loguru import logger  # <--- Professional logging

class EthicalSpider:
    def __init__(self):
        self.base_url = "http://quotes.toscrape.com"
        self.current_url = "/page/1/"
        self.output_file = os.path.join("data", "processed", "quotes_ethical.csv")
        self.all_quotes = []
        
        # Rate Limiting Settings
        self.min_delay = 1.0  # Minimum wait (seconds)
        self.max_delay = 3.0  # Maximum wait (seconds)

    def wait_respectfully(self):
        """Waits for a random amount of time to mimic human behavior."""
        delay = random.uniform(self.min_delay, self.max_delay)
        logger.info(f"⏳ Sleeping for {delay:.2f} seconds...")
        time.sleep(delay)

    def run(self):
        logger.info("🚀 Starting Ethical Crawler...")
        
        while self.current_url:
            full_url = self.base_url + self.current_url
            logger.info(f"📡 Requesting: {full_url}")
            
            # 1. Fetch
            start_time = time.time()
            try:
                response = requests.get(full_url)
                response.raise_for_status() # Check for errors (404, 500)
            except Exception as e:
                logger.error(f"❌ Connection failed: {e}")
                break
                
            # 2. Log timing
            elapsed = time.time() - start_time
            logger.debug(f"   -> Server responded in {elapsed:.2f}s")

            # 3. Parse & Extract
            soup = BeautifulSoup(response.text, "html.parser")
            quote_cards = soup.find_all("div", class_="quote")
            
            for card in quote_cards:
                text = card.find("span", class_="text").text
                author = card.find("small", class_="author").text
                
                self.all_quotes.append({"text": text, "author": author})

            logger.success(f"   -> Extracted {len(quote_cards)} quotes.")
            
            # 4. Find Next Page
            next_btn = soup.select_one("li.next > a")
            if next_btn:
                self.current_url = next_btn['href']
                # THIS IS THE KEY PART:
                self.wait_respectfully()
            else:
                logger.info("🛑 No 'Next' button found. Job done.")
                self.current_url = None

        self.save_to_csv()

    def save_to_csv(self):
        os.makedirs(os.path.dirname(self.output_file), exist_ok=True)
        with open(self.output_file, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["text", "author"])
            writer.writeheader()
            writer.writerows(self.all_quotes)
        logger.success(f"💾 Saved {len(self.all_quotes)} quotes to: {self.output_file}")

if __name__ == "__main__":
    spider = EthicalSpider()
    spider.run()