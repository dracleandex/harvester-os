from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from loguru import logger
import time

class SmartWaiterBot:
    def __init__(self):
        self.url = "http://quotes.toscrape.com/js-delayed/"
        self.driver = webdriver.Chrome()

    def run(self):
        logger.info("🕵️ Starting Smart Waiter Bot...")
        self.driver.get(self.url)

        try:
            # START THE CLOCK
            start_time = time.time()
            
            # --- STRATEGY 1: EXPLICIT WAIT ---
            # "I will give you exactly 15 seconds to show me the class 'quote'"
            # "If you show up in 2 seconds, I stop waiting immediately."
            logger.info("⏳ Waiting for quotes to appear...")
            
            wait = WebDriverWait(self.driver, 15) # 15 seconds max timeout
            
            # This is the "Condition" we are watching for
            quotes = wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "quote")))
            
            # STOP THE CLOCK
            end_time = time.time()
            duration = end_time - start_time
            
            logger.success(f"✅ Quotes appeared after {duration:.2f} seconds!")
            logger.info(f"   -> Found {len(quotes)} quotes.")
            
            for q in quotes[:3]: # Just print first 3
                print(f"      📝 {q.text[:40]}...")

        except TimeoutException:
            # --- STRATEGY 2: TIMEOUT HANDLING ---
            # If 15 seconds pass and nothing happens, we land here.
            # This prevents the bot from freezing forever.
            logger.error("❌ The website is too slow! Timed out after 15 seconds.")
            self.driver.save_screenshot("data/raw/screenshots/timeout_error.png")
            
        finally:
            self.driver.quit()

if __name__ == "__main__":
    bot = SmartWaiterBot()
    bot.run()