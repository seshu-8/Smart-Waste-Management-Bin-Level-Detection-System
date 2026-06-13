"""
sensor_simulator.py
--------------------
Simulates an HC-SR04 ultrasonic sensor reading for a smart waste bin.

In real hardware, this data comes from pulseIn() timing on the ESP32.
Here, we generate realistic distance values (in cm) based on a chosen
scenario, with small random noise added to mimic real sensor behaviour.
"""

import random


class BinSensorSimulator:
    """
    Simulates distance readings (cm) from an HC-SR04 sensor
    mounted at the top of a waste bin.

    bin_height_cm : total height of the bin (sensor to bottom)
    """

    # Pre-defined scenarios: distance from sensor to trash surface
    SCENARIOS = {
        "empty":        0.95,   # trash surface is near the bottom -> large distance
        "quarter_full": 0.75,
        "half_full":    0.50,
        "nearly_full":  0.20,
        "full":         0.05,   # trash surface is near the sensor -> small distance
    }

    def __init__(self, bin_height_cm: float = 100.0, noise_cm: float = 1.5):
        self.bin_height_cm = bin_height_cm
        self.noise_cm = noise_cm

    def read_distance(self, scenario: str = "half_full") -> float:
        """
        Returns a simulated distance reading in cm for the given scenario.

        scenario : one of 'empty', 'quarter_full', 'half_full',
                   'nearly_full', 'full', or 'random'
        """
        if scenario == "random":
            scenario = random.choice(list(self.SCENARIOS.keys()))

        if scenario not in self.SCENARIOS:
            raise ValueError(
                f"Unknown scenario '{scenario}'. "
                f"Choose from {list(self.SCENARIOS.keys()) + ['random']}"
            )

        # Fraction of bin height representing distance to trash surface
        fraction = self.SCENARIOS[scenario]
        base_distance = fraction * self.bin_height_cm

        # Add realistic sensor noise
        noise = random.uniform(-self.noise_cm, self.noise_cm)
        distance = base_distance + noise

        # Clamp to valid sensor range
        distance = max(0.0, min(distance, self.bin_height_cm))
        return round(distance, 2)


if __name__ == "__main__":
    sensor = BinSensorSimulator(bin_height_cm=100)
    for scenario in ["empty", "quarter_full", "half_full", "nearly_full", "full"]:
        print(f"{scenario:15s} -> distance = {sensor.read_distance(scenario)} cm")
