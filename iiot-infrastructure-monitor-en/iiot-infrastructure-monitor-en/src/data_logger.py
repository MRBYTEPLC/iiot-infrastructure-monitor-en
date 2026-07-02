"""
data_logger.py
----------------
Lightweight historian: logs every reading to a daily CSV file, similar
in concept to an industrial historian (PI, Wonderware Historian, etc.)
but implemented with Python's standard library for maximum portability
(no external dependencies).
"""

import csv
import os
import time


class DataLogger:
    def __init__(self, log_dir="data"):
        self.log_dir = log_dir
        os.makedirs(self.log_dir, exist_ok=True)
        self._current_file = None
        self._current_day = None
        self._writer = None
        self._fh = None

    def _ensure_file(self):
        today = time.strftime("%Y-%m-%d")
        if today != self._current_day:
            if self._fh:
                self._fh.close()
            self._current_day = today
            self._current_file = os.path.join(self.log_dir, f"historian_{today}.csv")
            is_new = not os.path.exists(self._current_file)
            self._fh = open(self._current_file, "a", newline="", encoding="utf-8")
            self._writer = csv.writer(self._fh)
            if is_new:
                self._writer.writerow(
                    ["timestamp", "device_id", "device_name", "location",
                     "sensor", "value", "unit", "status"]
                )

    def log_reading(self, device_reading):
        self._ensure_file()
        if device_reading.get("offline"):
            self._writer.writerow(
                [device_reading["timestamp"], device_reading["device_id"],
                 device_reading["device_name"], device_reading["location"],
                 "COMMUNICATION", "-", "-", "OFFLINE"]
            )
        else:
            for sensor, data in device_reading["readings"].items():
                self._writer.writerow(
                    [device_reading["timestamp"], device_reading["device_id"],
                     device_reading["device_name"], device_reading["location"],
                     sensor, data["value"], data["unit"], data["status"]]
                )
        self._fh.flush()

    def close(self):
        if self._fh:
            self._fh.close()
