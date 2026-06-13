# Wokwi Online Simulator Setup (No Hardware Needed)

[Wokwi](https://wokwi.com) lets you simulate the ESP32 + HC-SR04 + LCD + LEDs + buzzer circuit directly in your browser, run the actual `.ino` firmware, and even connect to the real internet (Wi-Fi works in Wokwi!) so it can talk to ThingSpeak for real.

This is the best of both worlds: real firmware code, simulated hardware, real cloud dashboard.

## 1. Create a new project

1. Go to https://wokwi.com → **New Project** → **ESP32**.
2. You'll get a default `sketch.ino` and `diagram.json`. Replace `sketch.ino` with the contents of `arduino_code/smart_bin_esp32.ino`.
3. Install the LCD library: click the **Library Manager** (book icon) and add `LiquidCrystal I2C` by Frank de Brabander.

## 2. Build the circuit

Replace `diagram.json` with the file `circuit_diagram/wokwi_diagram.json` provided in this repo (drag-and-drop or paste contents), OR build it manually by adding these parts from the parts panel:

| Part | Wokwi name |
|---|---|
| ESP32 DevKit | `wokwi-esp32-devkit-v1` |
| HC-SR04 | `wokwi-hc-sr04` |
| Buzzer | `wokwi-buzzer` |
| LEDs (Green/Yellow/Red) | `wokwi-led` |
| 16x2 I2C LCD | `wokwi-lcd1602` (set "I2C Address" to 0x27) |

Wire them exactly as described in `circuit_diagram/CIRCUIT_DIAGRAM.md`:
- HC-SR04 Trig → GPIO 5, Echo → GPIO 18
- Buzzer → GPIO 19
- Green/Yellow/Red LEDs → GPIO 21/22/23
- LCD SDA/SCL → GPIO 21/22 (use different pins than LEDs if both are present — see note below)

> **Pin conflict note:** GPIO 21/22 are the ESP32's default I2C pins (used by the LCD). If you also use them for LEDs, either move the LEDs to other free GPIOs (e.g., 25, 26, 27) or move the LCD's I2C pins. Wokwi's `diagram.json` provided here uses LEDs on GPIO 25/26/27 to avoid this conflict — update `arduino_code/smart_bin_esp32.ino` pin definitions to match if you use the provided diagram.

## 3. Simulate Wi-Fi (works out of the box in Wokwi)

Wokwi's ESP32 simulation includes a virtual Wi-Fi network connected to the real internet automatically — no extra config needed. In `smart_bin_esp32.ino`, set:

```cpp
const char* WIFI_SSID     = "Wokwi-GUEST";
const char* WIFI_PASSWORD = "";
```

This lets your simulated ESP32 actually push live data to your real ThingSpeak channel.

## 4. Simulating different bin-fill levels

The HC-SR04 part in Wokwi has a **"Distance"** slider in its properties panel (click the sensor). While the simulation is running:

1. Click the HC-SR04 sensor to open its attributes.
2. Drag the **Distance (cm)** slider:
   - High value (close to bin height, e.g. 90-100 cm) → simulates an **empty** bin
   - Mid value (~40-50 cm) → simulates a **half-full** bin
   - Low value (0-10 cm) → simulates a **full** bin
3. Watch the Serial Monitor, LCD, and LEDs update live, and confirm new entries appear on your ThingSpeak channel.

## 5. Running the simulation

1. Click the green **Play** button (top toolbar) to start.
2. Open the **Serial Monitor** to see distance, fill %, and status logs.
3. Adjust the HC-SR04 distance slider to walk through all scenarios (empty → half → full) and confirm:
   - LEDs change color (Green → Yellow → Red)
   - Buzzer beeps when status = FULL
   - LCD shows updated fill % and status
   - ThingSpeak dashboard receives new data points

## 6. Saving and sharing

- Wokwi projects can be saved to your account and shared via a public link.
- Add the Wokwi project link to your `README.md` (e.g., under a "Live Simulation" section) so anyone can run/view the simulation without installing anything — great for recruiters and proof-of-work.

```markdown
## Live Simulation
Try it directly in the browser (no hardware required): [Open in Wokwi](https://wokwi.com/projects/your-project-id)
```

## 7. Recording proof for screenshots

For the screenshot checklist (`images/SCREENSHOT_CHECKLIST.md`), capture:
- The Wokwi circuit view showing all components wired correctly
- The Serial Monitor output during a full run-through (empty → half → full)
- The LCD display showing "FULL" status with the red LED lit
- The ThingSpeak dashboard updating live from the Wokwi simulation
