import click
import os
import pandas as pd
import requests
import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from loguru import logger

# Project Imports
from src.core.base_scraper import BaseScraper
from src.core.config_loader import ConfigLoader
from src.extractors.universal_extractor import UniversalExtractor
from src.storage.checkpoint_manager import CheckpointManager
from src.monitoring.data_validator import DataValidator
from src.strategies.breadth_first import BreadthFirstStrategy
from src.strategies.depth_first import DepthFirstStrategy
from src.storage.db_writer import DBWriter
from src.visualization.report_generator import ReportGenerator

# --- HELPER FUNCTION: PHASE 1 CRAWLER (ROBUST VERSION) ---
def crawl_all_listings(base_url, output_file):
    """
    Crawls ALL pages to build the master list of book URLs (Discovery Phase).
    Includes User-Agent headers and Retries to prevent disconnections.
    """
    logger.info("🕵️ Starting Level 2 Crawl: Discovery Phase...")
    
    # Start at the main catalogue page
    current_url = urljoin(base_url, "catalogue/page-1.html")
    all_books = []
    page_count = 1
    
    # Create a Session to handle cookies/connection pooling
    session = requests.Session()
    # FAKE A REAL BROWSER to avoid being blocked
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
    })
    
    while current_url:
        logger.info(f"📂 Scanning Page {page_count}: {current_url}")
        
        success = False
        # Retry up to 3 times per page if connection drops
        for attempt in range(3):
            try:
                response = session.get(current_url, timeout=15)
                if response.status_code == 200:
                    success = True
                    break
                elif response.status_code == 404:
                    logger.warning("Page not found. Stopping.")
                    current_url = None
                    success = True
                    break
                else:
                    logger.warning(f"⚠️ Status {response.status_code}. Retrying...")
                    time.sleep(2)
            except requests.RequestException as e:
                logger.warning(f"⚠️ Connection error on attempt {attempt+1}: {e}")
                time.sleep(3)
        
        if not success:
            logger.error(f"❌ Failed to fetch {current_url} after 3 retries.")
            break

        # Process the HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 1. Find all books on this page
        articles = soup.select('article.product_pod')
        for article in articles:
            link_tag = article.select_one('h3 a')
            if link_tag:
                link = link_tag['href']
                # Ensure path includes 'catalogue/' if missing
                if "catalogue/" not in link:
                    link = "catalogue/" + link
                
                all_books.append({
                    'item_url': link,
                    'source_page': current_url
                })
        
        # 2. Find 'Next' button for pagination
        next_btn = soup.select_one('li.next a')
        if next_btn:
            current_url = urljoin(response.url, next_btn['href'])
            page_count += 1
            time.sleep(0.5) # Polite delay
        else:
            logger.info("🚫 No more 'Next' button found. Stopping crawl.")
            current_url = None # Stop loop

    # Save to CSV
    if all_books:
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        df = pd.DataFrame(all_books)
        df.to_csv(output_file, index=False)
        logger.success(f"✅ Discovery Complete! Found {len(df)} books across {page_count} pages.")
        return len(df)
    
    return 0

# --- CLI COMMANDS ---

@click.group()
@click.version_option("2.0.0")
def main():
    """🚀 ENTERPRISE HARVESTER: Professional Web Extraction Suite."""
    pass

@main.command()
@click.option("--site", default="books_toscrape", help="Site config (YAML filename).")
@click.option("--strategy", type=click.Choice(['breadth', 'depth']), default="breadth")
@click.option("--workers", type=int, default=5)
def scrape(site, strategy, workers):
    """🔥 Phase 3: Extract detail data from listing links."""
    try:
        loader = ConfigLoader(site)
        config = loader.config
        
        click.secho(f"📖 Profile: {config.get('site_name', site)}", fg="cyan", bold=True)
        
        scraper = BaseScraper(config.get('base_url'))
        checkpoint = CheckpointManager()
        validator = DataValidator()
        extractor = UniversalExtractor()

        input_file = config.get('paths', {}).get('input_data', "data/processed/companies.csv")
        if not os.path.exists(input_file):
            click.secho(f"❌ Error: {input_file} not found. Run discovery (run_all) first.", fg="red")
            return

        df_links = pd.read_csv(input_file)
        items = df_links.to_dict('records')

        strat_obj = BreadthFirstStrategy() if strategy == "breadth" else DepthFirstStrategy()
        
        results = strat_obj.run(
            items=items,
            scraper=scraper,
            extractor=extractor,
            checkpoint=checkpoint,
            validator=validator,
            num_workers=workers,
            selectors=config['levels']['level3']['selectors']
        )

        if results:
            output_file = config.get('paths', {}).get('output_data', "data/processed/final_details.csv")
            pd.DataFrame(results).to_csv(output_file, index=False)
            click.secho(f"🏁 Harvest Complete! Saved to {output_file}", fg="green", bold=True)

    except Exception as e:
        logger.exception(f"💥 Scrape failed: {e}")

@main.command()
@click.option("--input", required=True, type=click.Path(exists=True))
@click.option("--output", required=True)
def export(input, output):
    """📦 Professional Export: XLSX, JSON, SQLite, or HTML."""
    try:
        df = pd.read_csv(input)
        if output.endswith('.json'):
            df.to_json(output, orient="records", indent=4)
        elif output.endswith('.xlsx'):
            df.to_excel(output, index=False)
        elif output.endswith('.db'):
            db = DBWriter(output)
            db.save_df(df)
        elif output.endswith('.html'):
            ReportGenerator.generate_html(input, output)
        else:
            click.secho("❌ Unsupported format!", fg="red")
            return
            
        click.secho(f"🚀 Exported to {output}", fg="green")
    except Exception as e:
        click.secho(f"💥 Export error: {e}", fg="red")

@main.command(name="run_all")
@click.option("--site", default="books_toscrape")
def run_all(site):
    """⚡ AUTOMATION: Full Pipeline (Crawl -> Scrape -> Export)."""
    ctx = click.get_current_context()
    
    loader = ConfigLoader(site)
    base_url = loader.config.get('base_url')
    input_csv = "data/processed/companies.csv"  
    
    # 2. RUN PHASE 1: DISCOVERY (The Crawler)
    click.secho(f"🚀 Phase 1: Discovery - Crawling all pages...", fg="yellow", bold=True)
    count = crawl_all_listings(base_url, input_csv)
    
    if count == 0:
        click.secho("❌ No books found! Check connection.", fg="red")
        return

    # 3. RUN PHASE 2: HARVESTING
    click.secho(f"🚀 Phase 2: Harvesting details for {count} books...", fg="magenta", bold=True)
    
    checkpoint_path = "data/raw/checkpoint.json"
    if os.path.exists(checkpoint_path):
        os.remove(checkpoint_path)
        logger.info("🗑️ Cleared previous checkpoint for fresh run.")
        
    ctx.invoke(scrape, site=site, strategy='breadth', workers=10)
    
    # 4. EXPORT
    report_path = f"data/processed/{site}_report.html"
    ctx.invoke(export, input="data/processed/final_details.csv", output=report_path)
    
    click.secho(f"✅ Pipeline Finished! View report at: {report_path}", fg="green", bold=True)

if __name__ == "__main__":
    main()