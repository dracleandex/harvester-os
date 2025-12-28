import os
import time
from loguru import logger
from src.utils.hash_utils import generate_url_hash

class CacheManager:
    def __init__(self, cache_dir="data/cache", expiry_hours=24):
        self.cache_dir = cache_dir
        self.expiry_seconds = expiry_hours * 3600
        self.stats = {"hits": 0, "misses": 0}

    def _get_path(self, url, level):
        url_hash = generate_url_hash(url)
        directory = os.path.join(self.cache_dir, f"level{level}")
        os.makedirs(directory, exist_ok=True)
        return os.path.join(directory, f"{url_hash}.html")

    def get(self, url, level):
        path = self._get_path(url, level)
        if os.path.exists(path):
            file_age = time.time() - os.path.getmtime(path)
            if file_age < self.expiry_seconds:
                with open(path, "r", encoding="utf-8") as f:
                    self.stats["hits"] += 1
                    return f.read()
        self.stats["misses"] += 1
        return None

    def set(self, url, html, level):
        path = self._get_path(url, level)
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)

    def get_hit_rate(self):
        total = self.stats["hits"] + self.stats["misses"]
        return (self.stats["hits"] / total * 100) if total > 0 else 0