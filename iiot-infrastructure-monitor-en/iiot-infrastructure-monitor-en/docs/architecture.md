# Architecture — IIoT Infrastructure Monitor

## Overview

This application is a functional/educational reference for a typical
Industrial IoT (IIoT) infrastructure, implemented as a Python + Tkinter
desktop application so it can run without external servers — ideal for
plant-floor demos or as a development base in Thonny.

```
┌─────────────────────┐       ┌────────────────────┐      ┌───────────────────┐
│   Edge Devices        │       │   IIoTNetwork         │      │  Application (GUI)  │
│  (PLC / Gateway)      │──────▶│  (aggregator / bus)   │─────▶│  Dashboard          │
│  sensor_simulator.py │  poll │  sensor_simulator.py │ data  │  Trends             │
└─────────────────────┘       └────────────────────┘      │  Alarms             │
                                        │                    └───────────────────┘
                                        ▼
                          ┌───────────────────────────┐
                          │  AlarmManager               │
                          │  (transition detection)     │
                          └───────────────────────────┘
                                        │
                                        ▼
                          ┌───────────────────────────┐
                          │  DataLogger (CSV historian)  │
                          └───────────────────────────┘
```

## Components

### 1. Edge Layer (`src/sensor_simulator.py`)
- `Sensor`: models a single data point (temperature, vibration,
  pressure) with noise, drift, and occasional anomalous events.
- `EdgeDevice`: groups sensors belonging to a physical device
  (PLC/gateway), and also simulates communication loss/recovery.
- `IIoTNetwork`: orchestrates the scan (`poll_all`) of all devices,
  analogous to an MQTT broker or OPC-UA server aggregating data from
  multiple controllers.

**Migrating to real data**: to connect the app to a real PLC, replace
`EdgeDevice.poll()` with a Modbus TCP / OPC-UA / MQTT read, keeping the
same output dictionary structure. The rest of the application requires
no changes.

### 2. Alarm management (`src/alarm_manager.py`)
Detects per-sensor state transitions (NORMAL → WARNING → CRITICAL →
OFFLINE) using edge-triggered logic (an event is generated only when
the level changes, not on every scan cycle), avoiding event-log
saturation — the same principle used in real SCADA systems to prevent
"alarm flooding".

### 3. Historian (`src/data_logger.py`)
Logs every reading to a daily CSV file (`data/historian_YYYY-MM-DD.csv`),
enabling downstream analysis in Excel, Power BI, or Python/Pandas.

### 4. Graphical interface (`src/gui/`)
- `app.py`: main window, background polling thread (`threading`)
  communicating with the GUI via `queue.Queue` (the standard pattern
  for avoiding blocking Tkinter or accessing widgets from another
  thread).
- `dashboard_tab.py`: per-device cards with a status traffic light.
- `trends_tab.py`: trend chart (embedded matplotlib, with graceful
  degradation if matplotlib is not installed).
- `alarms_tab.py`: historical event table + summary counters.

## Suggested extensions
- Replace the simulator with a real **OPC-UA** (`python-opcua`) or
  **Modbus TCP** (`pymodbus`) client to read real PLCs.
- Publish/consume data over **MQTT** (`paho-mqtt`) to integrate with a
  central broker (standard IIoT architecture: Edge → Broker → Cloud).
- Export reports to PDF.
- Persist device configuration through the UI instead of manually
  editing `config.json`.
