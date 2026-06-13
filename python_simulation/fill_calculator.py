"""
fill_calculator.py
-------------------
Converts raw ultrasonic distance readings into a bin fill percentage,
and classifies the bin into a status category.

This module is shared logic - the same formulas are used in the
ESP32 firmware (arduino_code/smart_bin_esp32.ino) so that the
simulation and hardware implementation behave identically.
"""


class FillCalculator:
    """
    bin_height_cm   : total usable height of the bin (sensor to bottom)
    half_threshold  : fill % above which bin is considered HALF-FULL
    full_threshold  : fill % above which bin is considered FULL
    """

    def __init__(self, bin_height_cm: float = 100.0,
                 half_threshold: float = 50.0,
                 full_threshold: float = 85.0):
        self.bin_height_cm = bin_height_cm
        self.half_threshold = half_threshold
        self.full_threshold = full_threshold

    def calculate_fill_percent(self, distance_cm: float) -> float:
        """
        Fill % = ((bin_height - distance) / bin_height) * 100

        - distance == bin_height  -> 0% full (empty)
        - distance == 0           -> 100% full
        """
        fill = ((self.bin_height_cm - distance_cm) / self.bin_height_cm) * 100.0
        return round(max(0.0, min(fill, 100.0)), 2)

    def get_status(self, fill_percent: float) -> str:
        """Classify the bin based on fill percentage."""
        if fill_percent >= self.full_threshold:
            return "FULL"
        elif fill_percent >= self.half_threshold:
            return "HALF-FULL"
        return "EMPTY"

    def get_status_code(self, status: str) -> int:
        """Numeric encoding used for dashboard fields (e.g. ThingSpeak)."""
        return {"EMPTY": 0, "HALF-FULL": 1, "FULL": 2}.get(status, 0)

    def is_alert(self, status: str) -> bool:
        """Returns True if the bin needs collection (alert condition)."""
        return status == "FULL"


if __name__ == "__main__":
    calc = FillCalculator(bin_height_cm=100)
    for distance in [95, 75, 50, 20, 5]:
        fill = calc.calculate_fill_percent(distance)
        status = calc.get_status(fill)
        print(f"distance={distance:5.1f} cm -> fill={fill:5.1f}% -> status={status}")
