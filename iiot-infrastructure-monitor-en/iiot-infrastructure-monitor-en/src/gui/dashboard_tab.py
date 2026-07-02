"""
dashboard_tab.py
------------------
Main tab: shows the live status of each edge device and its sensors,
with color coding based on alarm level.
"""

import tkinter as tk
from tkinter import ttk

COLOR_NORMAL = "#1f9d55"
COLOR_WARN = "#d97706"
COLOR_CRIT = "#dc2626"
COLOR_OFFLINE = "#6b7280"

STATUS_COLOR = {
    "NORMAL": COLOR_NORMAL,
    "WARNING": COLOR_WARN,
    "CRITICAL": COLOR_CRIT,
    "OFFLINE": COLOR_OFFLINE,
}


class DashboardTab(ttk.Frame):
    def __init__(self, parent, network):
        super().__init__(parent, padding=12)
        self.network = network
        self.device_widgets = {}
        self._build()

    def _build(self):
        title = ttk.Label(
            self, text="Edge device status (plant floor)",
            font=("Segoe UI", 13, "bold")
        )
        title.pack(anchor="w", pady=(0, 10))

        cards_frame = ttk.Frame(self)
        cards_frame.pack(fill="both", expand=True)

        cols = 2
        for idx, device in enumerate(self.network.devices):
            row, col = divmod(idx, cols)
            card = self._build_device_card(cards_frame, device)
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
            cards_frame.grid_columnconfigure(col, weight=1)

    def _build_device_card(self, parent, device):
        card = ttk.LabelFrame(parent, text=f"{device.id} — {device.name}", padding=10)

        loc = ttk.Label(card, text=device.location, font=("Segoe UI", 9, "italic"))
        loc.pack(anchor="w", pady=(0, 6))

        status_row = ttk.Frame(card)
        status_row.pack(fill="x")
        conn_dot = tk.Label(status_row, text="●", fg=COLOR_NORMAL, font=("Segoe UI", 12))
        conn_dot.pack(side="left")
        conn_label = ttk.Label(status_row, text="Connected")
        conn_label.pack(side="left", padx=(4, 0))

        sensor_rows = {}
        for sensor_name in device.sensors:
            row = ttk.Frame(card)
            row.pack(fill="x", pady=3)
            label = ttk.Label(row, text=self._pretty(sensor_name), width=18, anchor="w")
            label.pack(side="left")
            value_lbl = tk.Label(row, text="--", font=("Consolas", 11, "bold"), width=10, anchor="e")
            value_lbl.pack(side="left")
            badge = tk.Label(row, text="NORMAL", fg="white", bg=COLOR_NORMAL,
                              font=("Segoe UI", 8, "bold"), width=12)
            badge.pack(side="left", padx=(8, 0))
            sensor_rows[sensor_name] = (value_lbl, badge)

        self.device_widgets[device.id] = {
            "conn_dot": conn_dot,
            "conn_label": conn_label,
            "sensors": sensor_rows,
        }
        return card

    @staticmethod
    def _pretty(sensor_name):
        base, unit = sensor_name.rsplit("_", 1)
        return f"{base.capitalize()} ({unit})"

    def update_reading(self, device_reading):
        widgets = self.device_widgets.get(device_reading["device_id"])
        if not widgets:
            return

        if device_reading.get("offline"):
            widgets["conn_dot"].config(fg=COLOR_OFFLINE)
            widgets["conn_label"].config(text="No communication")
            for value_lbl, badge in widgets["sensors"].values():
                value_lbl.config(text="--")
                badge.config(text="OFFLINE", bg=COLOR_OFFLINE)
            return

        widgets["conn_dot"].config(fg=COLOR_NORMAL)
        widgets["conn_label"].config(text="Connected")

        for sensor_name, data in device_reading["readings"].items():
            if sensor_name not in widgets["sensors"]:
                continue
            value_lbl, badge = widgets["sensors"][sensor_name]
            value_lbl.config(text=f'{data["value"]:.2f}')
            color = STATUS_COLOR.get(data["status"], COLOR_NORMAL)
            badge.config(text=data["status"], bg=color)
