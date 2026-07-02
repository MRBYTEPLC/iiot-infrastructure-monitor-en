# IIoT Infrastructure Monitor

A **Python + Tkinter** desktop application that simulates and visualizes an
**Industrial IoT (IIoT)** infrastructure: edge devices (PLCs / gateways)
with temperature, vibration, and pressure sensors, an alarm system, a CSV
historian, and real-time trends.

Designed to run **directly in Thonny IDE** (no extra setup) and also from
the command line.

![status](https://img.shields.io/badge/status-functional-brightgreen)
![python](https://img.shields.io/badge/python-3.8%2B-blue)
![license](https://img.shields.io/badge/license-MIT-lightgrey)

## Features

- **Live dashboard**: per-device cards with a status traffic light
  (Normal / Warning / Critical / No communication).
- **Real-time trends**: per-sensor charts (embedded matplotlib).
- **Alarm system**: state-transition detection, event table with
  timestamps, and summary counters.
- **CSV historian**: every reading is logged to `data/historian_YYYY-MM-DD.csv`.
- **Realistic simulation**: measurement noise, slow drift, and
  occasional anomalous events, plus simulated communication loss/recovery.
- **Decoupled architecture**: the data layer (`sensor_simulator.py`) can
  be swapped for a real OPC-UA / Modbus TCP / MQTT client without
  touching the rest of the application (see `docs/architecture.md`).
- **No required dependencies**: runs with just Python's standard
  library. matplotlib is optional (only needed for the Trends tab).

## Repository structure

```
iiot-infrastructure-monitor/
├── main.py                    # Entry point (run this file)
├── config.json                 # Device and alarm-threshold configuration
├── requirements.txt            # Optional dependency (matplotlib)
├── src/
│   ├── sensor_simulator.py     # Edge layer: simulated sensors and devices
│   ├── alarm_manager.py        # Alarm detection and control
│   ├── data_logger.py          # CSV historian
│   └── gui/
│       ├── app.py               # Main window / orchestration
│       ├── dashboard_tab.py     # Dashboard tab
│       ├── trends_tab.py        # Trends tab
│       └── alarms_tab.py        # Alarms tab
├── data/                       # CSV logs generated at runtime
└── docs/
    └── architecture.md         # Architecture diagram and details
```

## How to run in Thonny IDE

1. Download or clone this repository.
2. Open **Thonny**.
3. `File > Open...` and select `main.py`.
4. Press **F5** (or the ▶ Run button).
5. The application window opens automatically.

> **Note on matplotlib**: if the "Trends" tab shows an instructions
> message instead of the chart, install matplotlib from Thonny:
> `Tools > Manage packages > search "matplotlib" > Install`, then run
> `main.py` again.

## How to run from the command line

```bash
git clone https://github.com/your-username/iiot-infrastructure-monitor.git
cd iiot-infrastructure-monitor
pip install -r requirements.txt   # optional, only for trend charts
python main.py
```

Requires Python 3.8+ (tkinter is included in standard installs on
Windows/Mac; on Linux you may need `sudo apt install python3-tk`).

## Configuration

Devices, locations, and alarm thresholds are defined in `config.json`.
You can add, remove, or modify devices without touching the code:

```json
{
  "id": "EDGE-04",
  "name": "New Line",
  "location": "Plant C",
  "sensors": {
    "temperature_C": {"min": 18, "max": 95, "warn": 75, "crit": 90, "nominal": 45}
  }
}
```

## Roadmap / suggested extensions

- OPC-UA or Modbus TCP client to read real PLCs (Allen-Bradley,
  Siemens, etc.) instead of simulated data.
- MQTT integration for an Edge → Broker → Cloud architecture.
- PDF report export.
- User authentication and roles (Operator / Supervisor / Admin).

## License

MIT — see [LICENSE](LICENSE).
