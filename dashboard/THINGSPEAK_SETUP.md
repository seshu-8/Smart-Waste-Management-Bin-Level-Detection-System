# ThingSpeak Dashboard Setup Guide

ThingSpeak is a free IoT cloud platform that lets you visualize sensor data with gauges, charts, and historical logs — perfect for this project.

## 1. Create an account and channel

1. Go to https://thingspeak.com and sign up for a free account.
2. Click **New Channel**.
3. Name it something like `Smart Waste Bin Monitor`.
4. Enable and label the following fields:
   - **Field 1**: `Distance (cm)`
   - **Field 2**: `Fill Percentage (%)`
   - **Field 3**: `Bin Status Code` (0 = Empty, 1 = Half-Full, 2 = Full)
   - **Field 4**: `Alert Status` (0 = Normal, 1 = Alert)
5. Click **Save Channel**.
6. Go to the **API Keys** tab and copy the **Write API Key**.

## 2. Connect your code

- **ESP32**: Paste the Write API Key into `THINGSPEAK_API_KEY` in `arduino_code/smart_bin_esp32.ino`.
- **Python simulation**: Pass it as an argument: `python main.py --thingspeak YOUR_WRITE_API_KEY`.

> Note: ThingSpeak's free tier accepts updates roughly every 15 seconds. The ESP32 code uploads every 20 seconds by default.

## 3. Dashboard widget setup

On the channel's **Private View** tab, click **Add Widgets** and add:

| Widget Type | Field | Purpose |
|---|---|---|
| Gauge | Field 2 (Fill %) | Visual fill-level meter (0-100%) — set color zones: green 0-50, yellow 50-85, red 85-100 |
| Line Chart | Field 1 (Distance) | Raw sensor distance trend |
| Line Chart | Field 2 (Fill %) | Fill percentage trend over time |
| Numeric Display | Field 3 (Status Code) | Quick status readout |
| Numeric Display / Lamp | Field 4 (Alert) | ON when bin is full — used as the alert indicator |

## 4. Setting up alerts (ThingSpeak ThingHTTP / React)

1. Go to **Apps → React**.
2. Create a new React:
   - **Condition Type**: Numeric
   - **Test Frequency**: On Data Insertion
   - **Condition**: `Field 4` is `greater than or equal to` `1`
   - **Action**: Send email (or trigger a ThingHTTP webhook to Slack/Telegram)
3. This automatically notifies the waste collection team when a bin becomes FULL.

## 5. Historical data export

ThingSpeak channels store historical data automatically. Use **Data Export** to download CSV for further analysis, or use the `python_simulation/data_logger.py` CSV as a local equivalent.

## Alternative: Blynk Setup (Brief)

If you prefer Blynk instead of ThingSpeak:
1. Create a new project in the Blynk app, select ESP32 as the device.
2. Add Gauge, Value Display, and LED widgets, mapped to virtual pins V0-V3.
3. In the ESP32 code, replace the ThingSpeak HTTP call with `Blynk.virtualWrite(V0, fillPercent)` etc., using the Blynk library and your project's Auth Token.
4. Set up Blynk's **Automations** feature to send a push notification when the fill % virtual pin exceeds 85.
