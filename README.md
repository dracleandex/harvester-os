\# Harvester OS 🕷️📊



\*\*A robust, multi-threaded web scraper with a real-time monitoring dashboard.\*\*



I built this because I wanted to move beyond basic "script-kiddie" scrapers. I wanted something that could handle large datasets, manage its own state (so it doesn't crash and lose everything), and look good while doing it.



It’s currently set up to demo against \*Books to Scrape\*, scanning 1,000 items across 50 pages in under 3 minutes.



!\[Dashboard Preview](dashboard/static/Screenshot 2025-12-27 224127.png)





\## 🚀 Why I Built This

Most scrapers are fragile. They break if the internet hiccups, they get blocked easily, and you have to stare at a terminal to know if they're working. 



\*\*Harvester OS solves that by:\*\*

1\.  \*\*Separating Discovery from Harvesting:\*\* It first maps the entire site (Phase 1) before extracting details (Phase 2).

2\.  \*\*Concurrency:\*\* Uses `ThreadPoolExecutor` to scrape multiple pages at once without frying the CPU.

3\.  \*\*Resilience:\*\* Retry logic and Session management mean it doesn't crash on 404s or network drops.

4\.  \*\*UI:\*\* A Flask + Tailwind CSS dashboard to visualize the data live.



\## 🛠️ The Tech Stack

\* \*\*Core Logic:\*\* Python 3.14

\* \*\*Scraping:\*\* `requests`, `BeautifulSoup4` (no heavy Selenium unless necessary)

\* \*\*Data Processing:\*\* `pandas`, `urllib`

\* \*\*CLI:\*\* `click` (for that sweet command-line experience)

\* \*\*Dashboard:\*\* Flask, Tailwind CSS, Chart.js, AJAX polling



\## ⚙️ How It Works (Under the Hood)



The system uses a \*\*Strategy Pattern\*\* to keep things modular.







1\.  \*\*Discovery Phase:\*\* The crawler walks through pagination (1-50), grabbing every book URL and normalizing relative links.

2\.  \*\*Harvesting Phase:\*\* Threads spin up to visit those 1,000 URLs. Data is cleaned (removing currency symbols, fixing text) and saved to CSV.

3\.  \*\*The Dashboard:\*\* A Flask app watches the CSV file. It uses a "cache-busting" technique to poll for changes every 3 seconds, updating the charts without a page reload.



\## 📦 How to Run It



\### 1. Installation

Clone the repo and install the dependencies. I recommend using a virtual environment.



```bash

pip install -r requirements.txt

2\. The "One-Click" Run

You don't need to memorize complex commands. I built a pipeline command that handles the crawling, scraping, and export in one go:



Bash



python scripts/harvester.py run\_all --site books\_toscrape

3\. Launch the Dashboard

Want to see the graphs update in real-time?



Bash



python dashboard/app.py

Then open http://localhost:5000 in your browser.



Pro Tip: You can actually trigger the scraper directly from the UI using the "Start Harvester" button!



🐛 Challenges \& Lessons

Relative URLs: The biggest headache was the crawler picking up links like ../../catalogue/book.html. I had to implement strict urljoin logic to ensure the scraper didn't get lost.



Windows File Locking: Flask likes to hold onto the CSV file, which prevented the scraper from overwriting it. I added a "Nuclear Reset" logic to force-clean old data before a new run.



Bot Detection: I had to implement a proper User-Agent header rotation because even the sandbox site started dropping connections on me during high-speed crawling.



🔜 Future Plans

Add proxy rotation support.



Switch from CSV to SQLite for better concurrency.



Dockerize the whole application.

