import yaml
import os
from dotenv import load_dotenv

class ConfigLoader:
    def __init__(self, site_name):
        load_dotenv() # Load .env for secrets
        self.config_path = f"config/sites/{site_name}.yaml"
        self.config = self._load_yaml()

    def _load_yaml(self):
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"Config for {self.config_path} not found!")
        with open(self.config_path, 'r') as f:
            return yaml.safe_load(f)

    def get_selector(self, level, key=None):
        if key:
            return self.config['levels'][level]['selectors'].get(key)
        return self.config['levels'][level].get('selector')

    @property
    def rate_limits(self):
        return self.config.get('rate_limit', {})