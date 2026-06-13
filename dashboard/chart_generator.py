"""
chart_generator.py
-------------------
Generates visualization charts from the bin readings CSV log,
simulating what the ThingSpeak / Blynk cloud dashboard would show:
  - fill_trend.png : Fill % over time (line chart with threshold lines)
  - status_pie.png : Distribution of EMPTY / HALF-FULL / FULL readings
"""

import csv
import os
import matplotlib
matplotlib.use("Agg")  # No display needed - save directly to file
import matplotlib.pyplot as plt


def _load_data(csv_path):
    with open(csv_path, "r", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader)


def generate_dashboard_charts(csv_path: str, output_dir: str):
    os.makedirs(output_dir, exist_ok=True)
    data = _load_data(csv_path)

    if not data:
        print("No data available to chart.")
        return

    indices = list(range(1, len(data) + 1))
    fill_values = [float(r["fill_percent"]) for r in data]
    statuses = [r["status"] for r in data]

    # ---- Chart 1: Fill % trend with threshold lines ----
    plt.figure(figsize=(8, 4.5))
    plt.plot(indices, fill_values, marker="o", color="#1D9E75", label="Fill %")
    plt.axhline(y=85, color="#E24B4A", linestyle="--", label="Full threshold (85%)")
    plt.axhline(y=50, color="#EF9F27", linestyle="--", label="Half-full threshold (50%)")
    plt.title("Bin Fill Level Over Time")
    plt.xlabel("Reading #")
    plt.ylabel("Fill Percentage (%)")
    plt.ylim(0, 105)
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    fill_trend_path = os.path.join(output_dir, "fill_trend.png")
    plt.savefig(fill_trend_path, dpi=120)
    plt.close()
    print(f"Saved: {fill_trend_path}")

    # ---- Chart 2: Status distribution pie chart ----
    status_counts = {"EMPTY": 0, "HALF-FULL": 0, "FULL": 0}
    for s in statuses:
        if s in status_counts:
            status_counts[s] += 1

    labels = [k for k, v in status_counts.items() if v > 0]
    sizes = [v for v in status_counts.values() if v > 0]
    colors_map = {"EMPTY": "#639922", "HALF-FULL": "#EF9F27", "FULL": "#E24B4A"}
    colors_list = [colors_map[l] for l in labels]

    plt.figure(figsize=(5, 5))
    plt.pie(sizes, labels=labels, colors=colors_list, autopct="%1.0f%%", startangle=90)
    plt.title("Bin Status Distribution")
    plt.tight_layout()
    status_pie_path = os.path.join(output_dir, "status_pie.png")
    plt.savefig(status_pie_path, dpi=120)
    plt.close()
    print(f"Saved: {status_pie_path}")


if __name__ == "__main__":
    generate_dashboard_charts("../data/bin_readings.csv", "../outputs")
