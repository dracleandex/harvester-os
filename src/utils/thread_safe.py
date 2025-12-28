import threading
import json
import csv

class ThreadSafeStorage:
    def __init__(self):
        self.lock = threading.Lock()

    def safe_append_csv(self, file_path, data):
        with self.lock: # Only one thread enters this block at a time
            file_exists = os.path.isfile(file_path)
            with open(file_path, 'a', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=data.keys())
                if not file_exists:
                    writer.writeheader()
                writer.writerow(data)