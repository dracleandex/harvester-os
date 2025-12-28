import time
import os
import csv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from loguru import logger

class JsQuotesBot:
    def __init__(self):
        self.url = "http://quotes.toscrape.com/js/"
        self.screenshot_dir = os.path.join("data", "raw", "screenshots")
        self.output_file = os.path.join("data", "processed", "quotes_js.csv")
        self.scraped_data = [] # List to hold our data
        
        # Ensure folders exist
        os.makedirs(self.screenshot_dir, exist_ok=True)
        os.makedirs(os.path.dirname(self.output_file), exist_ok=True)
        
        # Modern Selenium setup (Auto-detects Chrome version)
        self.driver = webdriver.Chrome()

    def run(self):
        logger.info("🤖 Launching Browser for JS Content...")
        
        try:
            self.driver.get(self.url)

            # Wait for quotes to appear (Max 10 seconds)
            logger.info("⏳ Waiting for JavaScript to render quotes...")
            wait = WebDriverWait(self.driver, 10)
            wait.until(EC.presence_of_element_located((By.CLASS_NAME, "quote")))
            
            # Screenshot proof
            self.driver.save_screenshot(os.path.join(self.screenshot_dir, "debug_quotes_loaded.png"))

            # Extract Data
            quotes = self.driver.find_elements(By.CLASS_NAME, "quote")
            logger.info(f"🔎 Found {len(quotes)} quotes. Extracting now...")

            for q in quotes:
                text = q.find_element(By.CLASS_NAME, "text").text
                author = q.find_element(By.CLASS_NAME, "author").text
                
                # Add to our list
                self.scraped_data.append({
                    "text": text,
                    "author": author,
                    "source": "JavaScript Version"
                })
                
            # Save to CSV
            self.save_to_csv()

        except Exception as e:
            logger.error(f"❌ Something went wrong: {e}")
            self.driver.save_screenshot(os.path.join(self.screenshot_dir, "error_state.png"))
            
        finally:
            self.driver.quit()
            logger.info("👋 Browser Closed.")

    def save_to_csv(self):
        if not self.scraped_data:
            # THIS WAS THE PROBLEM LINE - It is fixed now:
            logger.warning("⚠️ No data to save!") 
            return

        with open(self.output_file, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["text", "author", "source"])
            writer.writeheader()
            writer.writerows(self.scraped_data)
            
        logger.success(f"💾 Success! Saved {len(self.scraped_data)} rows to: {self.output_file}")

if __name__ == "__main__":
    bot = JsQuotesBot()
    bot.run()