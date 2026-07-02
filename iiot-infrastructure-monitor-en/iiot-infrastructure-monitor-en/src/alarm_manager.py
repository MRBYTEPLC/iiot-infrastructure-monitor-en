"""
alarm_manager.py
-----------------
Manages the system's alarm state: detects state transitions
(NORMAL -> WARNING -> CRITICAL), keeps an event history, and avoids
"spamming" repeated alarms (simple debounce).
"""

import time
from collections import deque


class AlarmEvent:
    def __init__(self, device_id, device_name, sensor, value, unit, level):
        self.timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        self.device_id = device_id
        self.device_name = device_name
        self.sensor = sensor
        self.value = value
        self.unit = unit
        self.level = level

    def as_row(self):
        return (
            self.timestamp,
            self.device_id,
            self.device_name,
            self.sensor,
            f"{self.value} {self.unit}",
            self.level,
        )


class AlarmManager:
    def __init__(self, history_size=500):
        self._last_level = {}  # (device_id, sensor) -> last level
        self.history = deque(maxlen=history_size)
        self.active_count = {"NORMAL": 0, "WARNING": 0, "CRITICAL": 0}

    def process_reading(self, device_reading):
        """
        Processes a device reading and generates alarm events only when
        there is a level change (edge-triggered), not on every cycle.
        """
        new_events = []

        if device_reading.get("offline"):
            key = (device_reading["device_id"], "COMMUNICATION")
            if self._last_level.get(key) != "OFFLINE":
                self._last_level[key] = "OFFLINE"
                evt = AlarmEvent(
                    device_reading["device_id"],
                    device_reading["device_name"],
                    "Communication",
                    "-", "-",
                    "OFFLINE",
                )
                self.history.appendleft(evt)
                new_events.append(evt)
            return new_events

        for sensor_name, data in device_reading["readings"].items():
            key = (device_reading["device_id"], sensor_name)
            level = data["status"]
            if self._last_level.get(key) != level:
                self._last_level[key] = level
                if level in ("WARNING", "CRITICAL"):
                    evt = AlarmEvent(
                        device_reading["device_id"],
                        device_reading["device_name"],
                        sensor_name,
                        data["value"],
                        data["unit"],
                        level,
                    )
                    self.history.appendleft(evt)
                    new_events.append(evt)
        return new_events

    def current_levels(self):
        """Counts how many points are currently at each level."""
        counts = {"NORMAL": 0, "WARNING": 0, "CRITICAL": 0, "OFFLINE": 0}
        for level in self._last_level.values():
            counts[level] = counts.get(level, 0) + 1
        return counts
