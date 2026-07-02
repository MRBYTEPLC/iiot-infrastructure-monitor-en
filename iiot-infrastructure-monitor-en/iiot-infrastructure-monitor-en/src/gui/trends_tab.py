"""
trends_tab.py
---------------
Trends tab: plots the recent history of a selected sensor using
matplotlib embedded in Tkinter. If matplotlib is not installed, the
tab shows a message with install instructions instead of failing
(useful for minimal Thonny installs).
"""

import tkinter as tk
from tkinter import ttk
from collections import deque

try:
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

MAX_POINTS = 60


class TrendsTab(ttk.Frame):
    def __init__(self, parent, network):
        super().__init__(parent, padding=12)
        self.network = network
        self.history = {}  # (device_id, sensor) -> deque of values
        self._build()

    def _build(self):
        controls = ttk.Frame(self)
        controls.pack(fill="x", pady=(0, 10))

        ttk.Label(controls, text="Device:").pack(side="left")
        self.device_var = tk.StringVar()
        device_ids = [d.id for d in self.network.devices]
        self.device_combo = ttk.Combobox(
            controls, textvariable=self.device_var, values=device_ids,
            state="readonly", width=12
        )
        self.device_combo.pack(side="left", padx=(4, 16))
        self.device_combo.bind("<<ComboboxSelected>>", self._refresh_sensor_options)

        ttk.Label(controls, text="Sensor:").pack(side="left")
        self.sensor_var = tk.StringVar()
        self.sensor_combo = ttk.Combobox(
            controls, textvariable=self.sensor_var, state="readonly", width=18
        )
        self.sensor_combo.pack(side="left", padx=(4, 0))

        if device_ids:
            self.device_combo.current(0)
            self._refresh_sensor_options()

        if not MATPLOTLIB_AVAILABLE:
            msg = (
                "matplotlib is not installed.\n\n"
                "In Thonny: Tools > Manage packages > search 'matplotlib' > Install.\n"
                "Then restart the app to see the trend charts."
            )
            ttk.Label(self, text=msg, justify="left", foreground="#b91c1c").pack(pady=20)
            self.canvas = None
            return

        self.figure = Figure(figsize=(6.5, 4), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.ax.set_title("Real-time trend")
        self.ax.set_xlabel("Samples")
        self.ax.set_ylabel("Value")

        self.canvas_widget = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas_widget.get_tk_widget().pack(fill="both", expand=True)

    def _refresh_sensor_options(self, event=None):
        device = next((d for d in self.network.devices if d.id == self.device_var.get()), None)
        if not device:
            return
        sensors = list(device.sensors.keys())
        self.sensor_combo["values"] = sensors
        if sensors:
            self.sensor_combo.current(0)

    def record(self, device_reading):
        if device_reading.get("offline"):
            return
        for sensor_name, data in device_reading["readings"].items():
            key = (device_reading["device_id"], sensor_name)
            if key not in self.history:
                self.history[key] = deque(maxlen=MAX_POINTS)
            self.history[key].append(data["value"])

    def refresh_plot(self):
        if not MATPLOTLIB_AVAILABLE:
            return
        key = (self.device_var.get(), self.sensor_var.get())
        values = self.history.get(key)
        self.ax.clear()
        self.ax.set_title(f"Trend: {self.sensor_var.get()} — {self.device_var.get()}")
        self.ax.set_xlabel("Samples")
        self.ax.set_ylabel("Value")
        if values:
            self.ax.plot(list(values), color="#2563eb", linewidth=1.8)
        self.canvas_widget.draw()
