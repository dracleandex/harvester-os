import pytest
from src.strategies.breadth_first import BreadthFirstStrategy

def test_breadth_strategy_execution(mocker):
    # 1. Setup Mocks for all dependencies
    mock_scraper = mocker.Mock()
    mock_scraper.fetch_page.return_value = "<html><h1>Book Title</h1></html>"
    
    mock_extractor = mocker.Mock()
    mock_extractor.extract_from_config.return_value = {"title": "Book Title"}
    
    mock_checkpoint = mocker.Mock()
    mock_checkpoint.is_completed.return_value = False
    
    mock_validator = mocker.Mock()
    mock_validator.validate_book.return_value = {"is_valid": True}

    # 2. Run Strategy
    strategy = BreadthFirstStrategy()
    items = [{"item_url": "http://test.com/1"}]
    selectors = {"title": "h1"}
    
    results = strategy.run(items, mock_scraper, mock_extractor, 
                          mock_checkpoint, mock_validator, 1, selectors)

    # 3. Assertions
    assert len(results) == 1
    assert results[0]['title'] == "Book Title"