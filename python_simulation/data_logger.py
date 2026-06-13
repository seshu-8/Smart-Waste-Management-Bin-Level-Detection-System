"""
data_logger.py
---------------
Logs each bin reading to a CSV file for historical analysis and
for generating the Waste Bin Monitoring Report.
"""

import csv
import os


class DataLogger:
    HEADERS = ["timestamp", "bin_id", "distance_cm", "fill_percent", "status", "alert"]

    def __init__(self, filepath: str):
        self.filepath = filepath
        self._ensure_file_with_header()

    def _ensure_file_with_header(self):
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        file_exists = os.path.isfile(self.filepath)
        if not file_exists or os.path.getsize(self.filepath) == 0:
            with open(self.filepath, "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=self.HEADERS)
                writer.writeheader()

    def log_reading(self, timestamp, bin_id, distance_cm, fill_percent, status, alert):
        with open(self.filepath, "a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.HEADERS)
            writer.writerow({
                "timestamp": timestamp,
                "bin_id": bin_id,
                "distance_cm": distance_cm,
                "fill_percent": fill_percent,
                "status": status,
                "alert": alert,
            })

    def read_all(self):
        with open(self.filepath, "r", newline="") as f:
            reader = csv.DictReader(f)
            return list(reader)


if __name__ == "__main__":
    logger = DataLogger("../data/bin_readings.csv")
    logger.log_reading("2026-06-13 10:00:00", "BIN-01", 95.0, 5.0, "EMPTY", False)
    logger.log_reading("2026-06-13 10:01:00", "BIN-01", 5.0, 95.0, "FULL", True)
    print(logger.read_all())
