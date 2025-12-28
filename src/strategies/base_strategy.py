from abc import ABC, abstractmethod

class ScrapingStrategy(ABC):
    @abstractmethod
    def run(self, categories, scraper, extractor, checkpoint, validator):
        pass
