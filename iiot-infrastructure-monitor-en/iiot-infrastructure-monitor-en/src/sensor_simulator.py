"""
sensor_simulator.py
--------------------
Simulates the data acquisition layer (Edge Layer) of an Industrial IoT
infrastructure: edge devices (representing PLCs / gateways) that
publish sensor readings with realistic noise, slow drift, and a chance
of anomalous events (to exercise the alarm system).

In a real implementation, this class would be replaced by an OPC-UA,
Modbus TCP, or MQTT client reading tags from a PLC (Allen-Bradley,
Siemens, etc.). The public interface (get_reading) is intentionally
kept the same so the rest of the application doesn't need to change
when migrating from simulated to real data.
"""

import random
import time


class Sensor:
    """Represents a single sensor within an edge device."""

    def __init__(self, name, cfg):
        self.name = name
        self.min = cfg["min"]
        self.max = cfg["max"]
        self.warn = cfg["warn"]
        self.crit = cfg["crit"]
        self.value = cfg["nominal"]
        self._nominal = cfg["nominal"]
        self._drift = 0.0

    def next_value(self, anomaly_chance=0.01):
        """Generates the next simulated reading."""
        # Slow drift (simulates wear / changing process conditions)
        self._drift += random.uniform(-0.05, 0.05)
        self._drift = max(-3, min(3, self._drift))

        # Normal measurement noise
        noise = random.uniform(-0.6, 0.6)

        # Occasional anomalous event (spike simulating a process fault)
        spike = 0.0
        if random.random() < anomaly_chance:
            spike = random.uniform(self.warn - self._nominal, self.max - self._nominal)

        self.value = self._nominal + self._drift + noise + spike
        self.value = max(self.min, min(self.max, self.value))
        return round(self.value, 2)

    def status(self):
        """Returns the sensor status based on the configured thresholds."""
        if self.value >= self.crit:
            return "CRITICAL"
        if self.value >= self.warn:
            return "WARNING"
        return "NORMAL"


class EdgeDevice:
    """
    Represents an edge device (gateway/PLC) with one or more sensors.
    Also simulates network availability (online/offline) to exercise
    communication-loss handling, which is common on real plant floors.
    """

    def __init__(self, device_cfg):
        self.id = device_cfg["id"]
        self.name = device_cfg["name"]
        self.location = device_cfg["location"]
        self.sensors = {
            sname: Sensor(sname, scfg)
            for sname, scfg in device_cfg["sensors"].items()
        }
        self.online = True
        self._offline_chance = 0.003  # probability of losing communication
        self._reconnect_chance = 0.3

    def poll(self):
        """Simulates one scan cycle of the device."""
        if self.online:
            if random.random() < self._offline_chance:
                self.online = False
        else:
            if random.random() < self._reconnect_chance:
                self.online = True

        if not self.online:
            return None

        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        readings = {}
        for name, sensor in self.sensors.items():
            value = sensor.next_value()
            readings[name] = {
                "value": value,
                "status": sensor.status(),
                "unit": name.split("_")[-1],
            }
        return {
            "device_id": self.id,
            "device_name": self.name,
            "location": self.location,
            "timestamp": timestamp,
            "readings": readings,
        }


class IIoTNetwork:
    """
    Orchestrates the plant's set of edge devices, simulating the full
    Industrial IoT network (equivalent to an MQTT broker or OPC-UA
    server aggregating data from multiple PLCs).
    """

    def __init__(self, devices_cfg):
        self.devices = [EdgeDevice(cfg) for cfg in devices_cfg]

    def poll_all(self):
        """Scans all devices and returns their readings."""
        results = []
        for device in self.devices:
            reading = device.poll()
            if reading:
                results.append(reading)
            else:
                results.append({
                    "device_id": device.id,
                    "device_name": device.name,
                    "location": device.location,
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "readings": None,
                    "offline": True,
                })
        return results
