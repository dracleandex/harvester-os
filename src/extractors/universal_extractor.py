from bs4 import BeautifulSoup

class UniversalExtractor:
    @staticmethod
    def extract_from_config(html, selectors_config):
        """
        Dynamically extracts data based on the provided YAML selectors.
        """
        soup = BeautifulSoup(html, 'html.parser')
        results = {}
        
        for key, selector in selectors_config.items():
            element = soup.select_one(selector)
            # Clean text if element exists, else return None
            results[key] = element.get_text(strip=True) if element else None
            
        return results

    @staticmethod
    def extract_list(html, list_selector, link_selector=None):
        """
        Helper for Level 1/2 to find groups of links.
        """
        soup = BeautifulSoup(html, 'html.parser')
        items = []
        for element in soup.select(list_selector):
            link = element.select_one(link_selector) if link_selector else element
            if link and link.has_attr('href'):
                items.append({
                    "name": link.get_text(strip=True),
                    "url": link['href']
                })
        return items