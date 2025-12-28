import pytest
from src.core.base_scraper import BaseScraper

def test_fetch_page_success(mocker):
    """Verifies that a successful request returns HTML."""
    mock_get = mocker.patch('requests.Session.get')
    mock_get.return_value.status_code = 200
    mock_get.return_value.text = "<html><body>Test</body></html>"
    
    scraper = BaseScraper("http://test.com")
    html = scraper.fetch_page("http://test.com/page1")
    
    assert "Test" in html
    assert mock_get.called

def test_fetch_page_retry_on_failure(mocker):
    """Verifies that the scraper retries exactly the number of times specified."""
    mock_get = mocker.patch('requests.Session.get')
    # Simulate a Server Error
    mock_get.return_value.status_code = 500

    # Set retries to 2 for a faster test
    scraper = BaseScraper("http://test.com", max_retries=2)
    html = scraper.fetch_page("http://test.com/fail")

    assert html is None
    # Now this will be 2, matching your max_retries
    assert mock_get.call_count == 2