"""
report_generator.py
--------------------
Generates the "Waste Bin Monitoring Report" from the logged CSV data,
in two formats:
  1. A summary CSV (reports/waste_bin_report.csv)
  2. A formatted PDF (reports/waste_bin_report.pdf)
"""

import csv
import os
from datetime import datetime

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors


class ReportGenerator:
    def __init__(self, input_csv: str, output_dir: str):
        self.input_csv = input_csv
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def _load_data(self):
        with open(self.input_csv, "r", newline="") as f:
            reader = csv.DictReader(f)
            return list(reader)

    def generate_csv_report(self, filename="waste_bin_report.csv"):
        """Copies the raw log into the reports/ folder as the official report CSV."""
        data = self._load_data()
        output_path = os.path.join(self.output_dir, filename)
        if not data:
            print("No data to report.")
            return output_path

        with open(output_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)

        print(f"CSV report saved: {output_path}")
        return output_path

    def generate_pdf_report(self, filename="waste_bin_report.pdf"):
        """Generates a formatted PDF summary report."""
        data = self._load_data()
        output_path = os.path.join(self.output_dir, filename)

        styles = getSampleStyleSheet()
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        story = []

        story.append(Paragraph("Smart Waste Management - Bin Monitoring Report", styles["Title"]))
        story.append(Spacer(1, 12))
        story.append(Paragraph(
            f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            styles["Normal"]
        ))
        story.append(Spacer(1, 6))
        story.append(Paragraph(f"Total readings recorded: {len(data)}", styles["Normal"]))
        story.append(Spacer(1, 12))

        if data:
            # Summary stats
            full_count = sum(1 for r in data if r["status"] == "FULL")
            half_count = sum(1 for r in data if r["status"] == "HALF-FULL")
            empty_count = sum(1 for r in data if r["status"] == "EMPTY")

            summary_table_data = [
                ["Status", "Count"],
                ["EMPTY", str(empty_count)],
                ["HALF-FULL", str(half_count)],
                ["FULL", str(full_count)],
            ]
            summary_table = Table(summary_table_data, hAlign="LEFT")
            summary_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1D9E75")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ]))
            story.append(Paragraph("Status summary", styles["Heading2"]))
            story.append(summary_table)
            story.append(Spacer(1, 16))

            # Detailed table (last 20 readings to keep PDF concise)
            recent = data[-20:]
            table_data = [["Timestamp", "Bin ID", "Distance (cm)", "Fill %", "Status", "Alert"]]
            for r in recent:
                table_data.append([
                    r["timestamp"], r["bin_id"], r["distance_cm"],
                    r["fill_percent"], r["status"], r["alert"]
                ])

            detail_table = Table(table_data, hAlign="LEFT")
            detail_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#534AB7")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ]))
            story.append(Paragraph("Recent readings (last 20)", styles["Heading2"]))
            story.append(detail_table)
        else:
            story.append(Paragraph("No data available.", styles["Normal"]))

        doc.build(story)
        print(f"PDF report saved: {output_path}")
        return output_path


if __name__ == "__main__":
    gen = ReportGenerator(
        input_csv="../data/bin_readings.csv",
        output_dir="../reports"
    )
    gen.generate_csv_report()
    gen.generate_pdf_report()
