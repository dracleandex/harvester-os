import concurrent.futures
from tqdm import tqdm
from urllib.parse import urljoin # <--- IMPORTANT: This handles the URL merging

class BreadthFirstStrategy:
    def run(self, items, scraper, extractor, checkpoint, validator, num_workers, selectors):
        """
        Executes a Multi-Threaded Breadth-First Harvest with URL joining.
        """
        results = []

        def process_item(item):
            # 1. Get the relative path from the CSV
            relative_url = item.get('item_url')
            if not relative_url:
                return None
            
            # 2. FIX: Combine base_url (http://books.toscrape.com/) with relative path
            # This turns 'catalogue/abc.html' into 'http://books.toscrape.com/catalogue/abc.html'
            full_url = urljoin(scraper.base_url, relative_url)
            
            # 3. Check if we already did this one
            if checkpoint.is_completed(full_url):
                return None
            
            # 4. Fetch and Extract
            html = scraper.fetch_page(full_url, level=3)
            if html:
                details = extractor.extract_from_config(html, selectors)
                combined = {**item, **details}
                
                # Simple check: if we got a title, it's a success
                if combined.get('title'):
                    checkpoint.save_checkpoint(full_url, 3, len(items))
                    return combined
            return None

        with concurrent.futures.ThreadPoolExecutor(max_workers=num_workers) as executor:
            processed = list(tqdm(
                executor.map(process_item, items), 
                total=len(items), 
                desc="⚡ Breadth-First Harvest"
            ))
        
        return [r for r in processed if r is not None]