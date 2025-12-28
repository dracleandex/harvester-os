import concurrent.futures
from tqdm import tqdm
from urllib.parse import urljoin

class DepthFirstStrategy:
    def run(self, items, scraper, extractor, checkpoint, validator, num_workers, selectors):
        # Sort for depth focus
        sorted_items = sorted(items, key=lambda x: x.get('category_name', ''))
        results = []

        def process_item(item):
            relative_url = item.get('item_url')
            if not relative_url: return None
                
            # FIX: Join URLs
            full_url = urljoin(scraper.base_url, relative_url)
            
            if checkpoint.is_completed(full_url):
                return None
            
            html = scraper.fetch_page(full_url, level=3)
            if html:
                details = extractor.extract_from_config(html, selectors)
                combined = {**item, **details}
                
                if combined.get('title'):
                    checkpoint.save_checkpoint(full_url, 3, len(items))
                    return combined
            return None

        with concurrent.futures.ThreadPoolExecutor(max_workers=num_workers) as executor:
            processed = list(tqdm(executor.map(process_item, sorted_items), total=len(sorted_items), desc="⚡ Depth-First Harvest"))
        
        return [r for r in processed if r is not None]