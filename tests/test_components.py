import pytest
import os
from src.extractors.universal_extractor import UniversalExtractor

def test_universal_extractor_logic():
    # Mock HTML
    html = """
    <div class="product">
        <h1>Coding 101</h1>
        <p class="price">£29.99</p>
    </div>
    """
    # Mock YAML-style selectors
    selectors = {
        "title": "h1",
        "price": ".price"
    }
    
    extractor = UniversalExtractor()
    results = extractor.extract_from_config(html, selectors)
    
    assert results['title'] == "Coding 101"
    assert results['price'] == "£29.99"