from src.core.config_loader import ConfigLoader

def test_config_loading():
    # Assumes books_toscrape.yaml exists
    loader = ConfigLoader("books_toscrape")
    assert loader.config['base_url'] == "http://books.toscrape.com/"
    assert "level3" in loader.config['levels']