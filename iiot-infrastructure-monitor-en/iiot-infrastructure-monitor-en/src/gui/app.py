"""
app.py
--------
Main application window. Orchestrates:
  - IIoTNetwork (simulation / data acquisition layer)
  - AlarmManager (alarm event detection)
  - DataLogger (CSV historian)
  - GUI tabs: Dashboard, Trends, Alarms, About

Data polling runs on a separate daemon thread and communicates with
the GUI through a thread-safe queue (queue.Queue), following the
recommended pattern for Tkinter (never touch widgets from another
thread directly).
"""

import json
import os
import queue
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox

from src.sensor_simulator import IIoTNetwork
from src.alarm_manager import AlarmManager
from src.data_logger import DataLogger
from src.gui.dashboard_tab import DashboardTab
from src.gui.trends_tab import TrendsTab
from src.gui.alarms_tab import AlarmsTab

APP_TITLE = "IIoT Infrastructure Monitor — Plant Floor"
CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "config.json")


class IIoTApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1180x720")
        self.minsize(980, 620)

        self.config_data = self._load_config()
        self.network = IIoTNetwork(self.config_data["devices"])
        self.alarm_manager = AlarmManager()
        self.logger = DataLogger(self.config_data.get("log_directory", "data"))
        self.poll_interval = self.config_data.get("poll_interval_ms", 1000) / 1000.0

        self._queue = queue.Queue()
        self._running = True
        self._paused = False

        self._build_style()
        self._build_layout()

        self._worker = threading.Thread(target=self._poll_loop, daemon=True)
        self._worker.start()

        self.after(200, self._drain_queue)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _load_config(self):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as exc:
            messagebox.showerror("Configuration error",
                                  f"Could not read config.json:\n{exc}")
            raise

    def _build_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

    def _build_layout(self):
        header = ttk.Frame(self, padding=(14, 10))
        header.pack(fill="x")

        title_lbl = ttk.Label(header, text=APP_TITLE, font=("Segoe UI", 15, "bold"))
        title_lbl.pack(side="left")

        self.pause_btn = ttk.Button(header, text="Pause", command=self._toggle_pause)
        self.pause_btn.pack(side="right", padx=(6, 0))

        self.status_lbl = ttk.Label(header, text="● Running", foreground="#1f9d55")
        self.status_lbl.pack(side="right", padx=(0, 12))

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.dashboard_tab = DashboardTab(notebook, self.network)
        self.trends_tab = TrendsTab(notebook, self.network)
        self.alarms_tab = AlarmsTab(notebook)
        about_tab = self._build_about_tab(notebook)

        notebook.add(self.dashboard_tab, text="  Dashboard  ")
        notebook.add(self.trends_tab, text="  Trends  ")
        notebook.add(self.alarms_tab, text="  Alarms  ")
        notebook.add(about_tab, text="  About  ")

        self.notebook = notebook
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

    def _build_about_tab(self, parent):
        frame = ttk.Frame(parent, padding=20)
        text = (
            "IIoT Infrastructure Monitor\n\n"
            "Reference application for monitoring Industrial IoT "
            "infrastructure: data acquisition from edge devices "
            "(PLCs / gateways), alarm detection, CSV historian, and "
            "real-time trends.\n\n"
            "Architecture (see docs/architecture.md):\n"
            "  Edge Devices → IIoTNetwork → AlarmManager / DataLogger → GUI\n\n"
            "The simulation layer (src/sensor_simulator.py) can be "
            "replaced with an OPC-UA, Modbus TCP, or MQTT client without "
            "modifying the rest of the application.\n\n"
            "Designed to run as-is in Thonny IDE."
        )
        ttk.Label(frame, text=text, justify="left", wraplength=760).pack(anchor="w")
        return frame

    def _on_tab_changed(self, event):
        if self.notebook.tab(self.notebook.select(), "text").strip() == "Trends":
            self.trends_tab.refresh_plot()

    def _toggle_pause(self):
        self._paused = not self._paused
        if self._paused:
            self.pause_btn.config(text="Resume")
            self.status_lbl.config(text="● Paused", foreground="#d97706")
        else:
            self.pause_btn.config(text="Pause")
            self.status_lbl.config(text="● Running", foreground="#1f9d55")

    def _poll_loop(self):
        while self._running:
            if not self._paused:
                readings = self.network.poll_all()
                self._queue.put(readings)
            time.sleep(self.poll_interval)

    def _drain_queue(self):
        try:
            while True:
                readings = self._queue.get_nowait()
                self._handle_readings(readings)
        except queue.Empty:
            pass
        if self._running:
            self.after(200, self._drain_queue)

    def _handle_readings(self, readings):
        for device_reading in readings:
            self.dashboard_tab.update_reading(device_reading)
            self.trends_tab.record(device_reading)
            self.logger.log_reading(device_reading)

            events = self.alarm_manager.process_reading(device_reading)
            for evt in events:
                self.alarms_tab.add_event(evt)

        self.alarms_tab.update_summary(self.alarm_manager.current_levels())

        if self.notebook.tab(self.notebook.select(), "text").strip() == "Trends":
            self.trends_tab.refresh_plot()

    def _on_close(self):
        self._running = False
        self.logger.close()
        self.destroy()


def run():
    app = IIoTApp()
    app.mainloop()
