"""
thingspeak_uploader.py
-----------------------
Optional module to push simulated bin data to a real ThingSpeak channel,
so the Python simulation can drive the SAME cloud dashboard as the
ESP32 hardware implementation.

If you don't have a ThingSpeak account / API key, simply skip calling
this module - the simulation will still log to CSV and print to console.

Setup:
1. Create a free account at https://thingspeak.com
2. Create a new Channel with 4 fields:
     field1 = Distance (cm)
     field2 = Fill Percentage
     field3 = Bin Status Code (0=Empty, 1=Half-Full, 2=Full)
     field4 = Alert Status (0/1)
3. Copy your channel's "Write API Key" and paste it below or pass it in.
"""

import requests


class ThingSpeakUploader:
    BASE_URL = "https://api.thingspeak.com/update"

    def __init__(self, api_key: str):
        self.api_key = api_key

    def upload(self, distance_cm, fill_percent, status_code, alert_code, timeout=5):
        """
        Sends one data point to ThingSpeak. Returns True on success.
        ThingSpeak free tier allows updates roughly every 15 seconds.
        """
        if not self.api_key or self.api_key == "YOUR_WRITE_API_KEY":
            print("[ThingSpeak] No API key configured - skipping upload.")
            return False

        params = {
            "api_key": self.api_key,
            "field1": distance_cm,
            "field2": fill_percent,
            "field3": status_code,
            "field4": alert_code,
        }

        try:
            response = requests.get(self.BASE_URL, params=params, timeout=timeout)
            if response.status_code == 200 and response.text != "0":
                print(f"[ThingSpeak] Upload success. Entry ID: {response.text}")
                return True
            else:
                print(f"[ThingSpeak] Upload failed. Response: {response.text}")
                return False
        except requests.RequestException as e:
            print(f"[ThingSpeak] Network error: {e}")
            return False


if __name__ == "__main__":
    uploader = ThingSpeakUploader(api_key="YOUR_WRITE_API_KEY")
    uploader.upload(distance_cm=20, fill_percent=80, status_code=1, alert_code=0)
