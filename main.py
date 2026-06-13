"""
main.py
-------
Main entry point for the Smart Waste Management & Bin Level Detection
System - Virtual Simulation.

Run this file to:
  1. Simulate ultrasonic sensor readings across multiple bin-fill scenarios
  2. Calculate fill percentage and bin status for each reading
  3. Trigger alerts when a bin becomes FULL
  4. Log every reading to data/bin_readings.csv
  5. Generate dashboard charts (PNG) in outputs/
  6. Generate CSV + PDF monitoring reports in reports/
  7. (Optional) Push data to a real ThingSpeak channel

USAGE:
    python main.py
    python main.py --cycles 20 --interval 0
    python main.py --thingspeak YOUR_WRITE_API_KEY
"""

import argparse
import time
from datetime import datetime

from python_simulation.sensor_simulator import BinSensorSimulator
from python_simulation.fill_calculator import FillCalculator
from python_simulation.alert_system import AlertSystem
from python_simulation.data_logger import DataLogger
from python_simulation.thingspeak_uploader import ThingSpeakUploader
from python_simulation.report_generator import ReportGenerator
from dashboard.chart_generator import generate_dashboard_charts


# Scenario sequence simulates a bin filling up over time
SCENARIO_SEQUENCE = [
    "empty", "empty", "quarter_full", "quarter_full",
    "half_full", "half_full", "nearly_full", "nearly_full",
    "full", "full",
]

BIN_ID = "BIN-01"
BIN_HEIGHT_CM = 100.0


def run_simulation(cycles: int, interval: float, thingspeak_key: str = None):
    sensor = BinSensorSimulator(bin_height_cm=BIN_HEIGHT_CM)
    calculator = FillCalculator(bin_height_cm=BIN_HEIGHT_CM)
    alerts = AlertSystem()
    logger = DataLogger("data/bin_readings.csv")
    uploader = ThingSpeakUploader(api_key=thingspeak_key) if thingspeak_key else None

    print("=" * 60)
    print("Smart Waste Management & Bin Level Detection System")
    print("Virtual Simulation Mode")
    print("=" * 60)

    for i in range(cycles):
        scenario = SCENARIO_SEQUENCE[i % len(SCENARIO_SEQUENCE)]

        distance = sensor.read_distance(scenario)
        fill_percent = calculator.calculate_fill_percent(distance)
        status = calculator.get_status(fill_percent)
        status_code = calculator.get_status_code(status)
        alert_record = alerts.check_and_alert(BIN_ID, fill_percent, status)
        alert_flag = alert_record["alert"]

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        logger.log_reading(timestamp, BIN_ID, distance, fill_percent, status, alert_flag)

        if uploader:
            uploader.upload(
                distance_cm=distance,
                fill_percent=fill_percent,
                status_code=status_code,
                alert_code=int(alert_flag),
            )

        if interval > 0:
            time.sleep(interval)

    print("\nSimulation complete. Generating dashboard charts and reports...\n")

    generate_dashboard_charts("data/bin_readings.csv", "outputs")

    report_gen = ReportGenerator("data/bin_readings.csv", "reports")
    report_gen.generate_csv_report()
    report_gen.generate_pdf_report()

    print("\nAll outputs generated:")
    print("  - data/bin_readings.csv      (raw sensor log)")
    print("  - outputs/fill_trend.png     (fill % over time)")
    print("  - outputs/status_pie.png     (status distribution)")
    print("  - reports/waste_bin_report.csv")
    print("  - reports/waste_bin_report.pdf")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Smart Waste Management Simulation")
    parser.add_argument("--cycles", type=int, default=10,
                         help="Number of sensor readings to simulate (default: 10)")
    parser.add_argument("--interval", type=float, default=0,
                         help="Seconds to wait between readings (default: 0)")
    parser.add_argument("--thingspeak", type=str, default=None,
                         help="ThingSpeak Write API Key (optional)")
    args = parser.parse_args()

    run_simulation(cycles=args.cycles, interval=args.interval, thingspeak_key=args.thingspeak)
