"""
alarms_tab.py
---------------
Alarms tab: shows the event history (state transitions) in a table,
along with summary counters per level.
"""

import tkinter as tk
from tkinter import ttk


class AlarmsTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=12)
        self._build()

    def _build(self):
        summary = ttk.Frame(self)
        summary.pack(fill="x", pady=(0, 10))

        self.summary_labels = {}
        for level, color in [
            ("CRITICAL", "#dc2626"), ("WARNING", "#d97706"),
            ("NORMAL", "#1f9d55"), ("OFFLINE", "#6b7280"),
        ]:
            box = tk.Label(
                summary, text=f"{level}: 0", fg="white", bg=color,
                font=("Segoe UI", 9, "bold"), width=16, pady=4
            )
            box.pack(side="left", padx=4)
            self.summary_labels[level] = box

        columns = ("timestamp", "device_id", "device_name", "sensor", "value", "level")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=18)
        headers = {
            "timestamp": "Timestamp", "device_id": "ID", "device_name": "Device",
            "sensor": "Sensor", "value": "Value", "level": "Level",
        }
        widths = {
            "timestamp": 140, "device_id": 70, "device_name": 220,
            "sensor": 130, "value": 100, "level": 100,
        }
        for col in columns:
            self.tree.heading(col, text=headers[col])
            self.tree.column(col, width=widths[col], anchor="w")

        self.tree.tag_configure("CRITICAL", background="#fecaca")
        self.tree.tag_configure("WARNING", background="#fed7aa")
        self.tree.tag_configure("OFFLINE", background="#e5e7eb")

        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def add_event(self, event):
        self.tree.insert("", 0, values=event.as_row(), tags=(event.level,))

    def update_summary(self, counts):
        for level, box in self.summary_labels.items():
            box.config(text=f"{level}: {counts.get(level, 0)}")
