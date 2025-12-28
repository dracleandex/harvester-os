import json
import os
from datetime import datetime

class CheckpointManager:
    def __init__(self, file_path="data/raw/checkpoint.json"):
        self.file_path = file_path
        self.state = self._load()

    def _load(self):
        if os.path.exists(self.file_path):
            with open(self.file_path, 'r') as f:
                return json.load(f)
        return {
            "timestamp": "",
            "current_level": 1,
            "completed_items": [],
            "total_items": 0
        }

    def is_completed(self, item_id):
        return item_id in self.state["completed_items"]

    def save_checkpoint(self, item_id, level, total):
        if item_id not in self.state["completed_items"]:
            self.state["completed_items"].append(item_id)
        
        self.state["timestamp"] = datetime.now().isoformat()
        self.state["current_level"] = level
        self.state["total_items"] = total
        
        with open(self.file_path, 'w') as f:
            json.dump(self.state, f, indent=4)