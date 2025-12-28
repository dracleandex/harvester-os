class StrategySelector:
    @staticmethod
    def get_strategy(name, scraper, extractor, checkpoint):
        strategies = {
            "depth": DepthFirstStrategy,
            "breadth": BreadthFirstStrategy
        }
        strategy_class = strategies.get(name.lower())
        return strategy_class(scraper, extractor, checkpoint)

