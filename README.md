# Smart Waste Management & Bin Level Detection System

An IoT-based system that monitors waste bin fill levels in real-time using an ultrasonic sensor, sends data to a cloud dashboard, and triggers alerts when a bin needs collection — reducing unnecessary truck trips and preventing overflow.

This repository includes **both** a hardware (ESP32) implementation **and** a full Python virtual simulation, so it can be run, tested, and demonstrated **with or without physical hardware**.

---

## Overview

Traditional waste collection follows fixed schedules and routes regardless of how full a bin actually is — wasting fuel on near-empty bins while sometimes missing overflowing ones. This project replaces that guesswork with real-time, sensor-driven data: an HC-SR04 ultrasonic sensor measures the distance to the trash surface, an ESP32 converts that into a fill percentage, classifies the bin's status, drives local alerts (LED/buzzer/LCD), and streams the data to a ThingSpeak cloud dashboard for remote monitoring and collection planning.

## Problem Statement

- Garbage trucks visit bins on fixed schedules, regardless of actual fill level.
- Half-empty bins are collected, wasting fuel, time, and labor.
- Overflowing bins are sometimes missed, causing litter and hygiene issues.
- No real-time visibility for municipal/operations teams.

**Solution:** Real-time bin-level sensing + cloud dashboard + automated alerts = data-driven collection routes.

## Components Used

| Component | Purpose |
|---|---|
| ESP32 | Main microcontroller, Wi-Fi enabled |
| HC-SR04 Ultrasonic Sensor | Measures distance to trash surface |
| Buzzer | Local audio alert when bin is full |
| LEDs (Green/Yellow/Red) | Visual fill-level status |
| 16x2 I2C LCD | On-bin display of fill % and status |
| ThingSpeak | Cloud dashboard for remote monitoring |

## Architecture

```
Ultrasonic Sensor → ESP32 → Fill % Calculation → Cloud Dashboard → Alert System → Collection Decision
```

- **Input:** Bin height (configured), live distance reading
- **Processing:** Distance → fill % → threshold comparison → status (EMPTY / HALF-FULL / FULL)
- **Output:** Local indicators (LED/buzzer/LCD), cloud dashboard (gauges, charts), collection alert

## Features

- Real-time ultrasonic distance measurement and fill % calculation
- Three-tier status classification with configurable thresholds
- Local alerts via LED, buzzer, and LCD
- Cloud dashboard integration (ThingSpeak) with historical charts
- Full Python virtual simulation — no hardware required
- CSV data logging of every reading
- Automated chart generation (fill trend, status distribution)
- CSV + PDF "Waste Bin Monitoring Report" generation
- Modular, commented, beginner-friendly code

## Folder Structure

```
Smart-Waste-Management-Bin-Level-Detection-System/
├── arduino_code/          # ESP32 firmware (.ino)
├── python_simulation/      # Sensor sim, fill calc, alerts, logging, uploader
├── dashboard/              # Chart generator + ThingSpeak setup docs
├── data/                   # CSV sensor logs (generated)
├── outputs/                # Generated charts (PNG)
├── images/                 # Screenshots for README/proof
├── circuit_diagram/        # Wiring diagrams, Wokwi setup & circuit JSON
├── reports/                # Generated CSV/PDF monitoring reports
├── docs/                   # Additional documentation
├── README.md
├── requirements.txt
└── main.py                 # Entry point for the simulation
```

## Setup

### Option 1: Run the virtual simulation (no hardware needed)

```bash
git clone https://github.com/<your-username>/Smart-Waste-Management-Bin-Level-Detection-System.git
cd Smart-Waste-Management-Bin-Level-Detection-System
pip install -r requirements.txt
```

### Option 2: Run the ESP32 firmware in Wokwi (no hardware needed)

Run the exact same `.ino` firmware against a simulated circuit (HC-SR04, LCD, LEDs, buzzer) with real Wi-Fi/internet access in your browser via [Wokwi](https://wokwi.com). See `circuit_diagram/WOKWI_SETUP.md` for step-by-step instructions and `circuit_diagram/wokwi_diagram.json` for the ready-made circuit.

### Option 3: Run on real hardware (ESP32)

1. Install the Arduino IDE and ESP32 board support.
2. Install the `LiquidCrystal_I2C` library (by Frank de Brabander).
3. Wire the components as described in `circuit_diagram/`.
4. Open `arduino_code/smart_bin_esp32.ino`, update Wi-Fi credentials and ThingSpeak API key.
5. Upload to your ESP32.

## Execution

```bash
# Run a 10-reading simulation (default)
python main.py

# Run a longer simulation with delays between readings
python main.py --cycles 30 --interval 1

# Also push simulated data to a real ThingSpeak channel
python main.py --cycles 20 --thingspeak YOUR_WRITE_API_KEY
```

This generates:
- `data/bin_readings.csv` — raw sensor log
- `outputs/fill_trend.png` — fill % over time chart
- `outputs/status_pie.png` — status distribution pie chart
- `reports/waste_bin_report.csv` and `reports/waste_bin_report.pdf` — monitoring reports

## Dashboard

The system integrates with **ThingSpeak** (free IoT cloud platform). See `dashboard/THINGSPEAK_SETUP.md` for step-by-step setup including channel fields, gauge widgets, and alert configuration.

Fields used:
- Field 1: Distance (cm)
- Field 2: Fill Percentage (%)
- Field 3: Bin Status Code (0=Empty, 1=Half-Full, 2=Full)
- Field 4: Alert Status (0/1)

## Sample Output

```
[OK] Bin 'BIN-01' is empty (4.09%). No action needed.
[INFO] Bin 'BIN-01' is half full (50.89%). Monitor.
[ALERT] Bin 'BIN-01' is FULL (95.18%). Collection required immediately.
```

## Screenshots

See `images/SCREENSHOT_CHECKLIST.md` for the full list of screenshots to capture for this repository (project structure, circuit diagram, sensor output, dashboard, alerts, reports, GitHub preview).

## Future Improvements

- Migrate to MQTT + Node-RED for multi-bin, low-latency monitoring (Option C architecture)
- Add GPS module for bin location tracking on a city map
- Predictive fill-rate forecasting using historical data (ML)
- Mobile app with push notifications for collection crews
- Solar-powered battery management for outdoor deployment
- Route optimization algorithm based on multiple bin statuses

## License

This project is open-sourced for educational purposes under the MIT License.
