"""
alert_system.py
----------------
Generates alerts when a bin reaches the FULL threshold.
In hardware, this maps to buzzer + red LED. In simulation,
it prints/logs an alert message and can optionally trigger
a webhook/email notification (left as an extension point).
"""

from datetime import datetime


class AlertSystem:
    def __init__(self):
        self.alert_log = []
        self._was_full = {}  # tracks last FULL state per bin_id, for rising-edge detection

    def check_and_alert(self, bin_id: str, fill_percent: float, status: str) -> dict:
        """
        Evaluates the bin status and generates an alert record if FULL.
        Returns a dict describing the alert (or a 'normal' record).

        'alert' is True only on the RISING EDGE (first reading where the
        bin becomes FULL after not being full). This prevents repeated
        alert emails from ThingSpeak React while the bin stays full.
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        was_full = self._was_full.get(bin_id, False)
        is_full = (status == "FULL")
        rising_edge = is_full and not was_full
        self._was_full[bin_id] = is_full

        if status == "FULL":
            message = (
                f"[ALERT] Bin '{bin_id}' is FULL ({fill_percent}%). "
                f"Collection required immediately."
            )
            if not rising_edge:
                message += " (already alerted - suppressing repeat notification)"
            record = {
                "timestamp": timestamp,
                "bin_id": bin_id,
                "fill_percent": fill_percent,
                "status": status,
                "alert": rising_edge,
                "message": message,
            }
            print(message)
        elif status == "HALF-FULL":
            message = f"[INFO] Bin '{bin_id}' is half full ({fill_percent}%). Monitor."
            record = {
                "timestamp": timestamp,
                "bin_id": bin_id,
                "fill_percent": fill_percent,
                "status": status,
                "alert": False,
                "message": message,
            }
            print(message)
        else:
            message = f"[OK] Bin '{bin_id}' is empty ({fill_percent}%). No action needed."
            record = {
                "timestamp": timestamp,
                "bin_id": bin_id,
                "fill_percent": fill_percent,
                "status": status,
                "alert": False,
                "message": message,
            }
            print(message)

        self.alert_log.append(record)
        return record

    def get_active_alerts(self) -> list:
        """Returns all records where an alert was triggered."""
        return [r for r in self.alert_log if r["alert"]]


if __name__ == "__main__":
    alert_system = AlertSystem()
    alert_system.check_and_alert("BIN-01", 30, "EMPTY")
    alert_system.check_and_alert("BIN-01", 65, "HALF-FULL")
    alert_system.check_and_alert("BIN-01", 92, "FULL")
    print("\nActive alerts:", alert_system.get_active_alerts())
