from datetime import datetime

class ProgressMonitor:
    def __init__(self, total_items):
        self.total = total_items
        self.start_time = datetime.now()
        self.success_count = 0
        self.error_count = 0

    def get_stats(self, current_item_name):
        """Returns a dictionary of stats to display in the progress bar."""
        elapsed = (datetime.now() - self.start_time).total_seconds()
        items_per_sec = self.success_count / elapsed if elapsed > 0 else 0
        
        return {
            "Success": self.success_count,
            "Errors": self.error_count,
            "Speed": f"{items_per_sec:.2f} it/s",
            "Current": current_item_name[:15]
        }