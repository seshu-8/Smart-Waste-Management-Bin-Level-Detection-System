# Circuit Diagram & Wiring Guide

## Components

- ESP32 DevKit (38-pin)
- HC-SR04 Ultrasonic Sensor
- 16x2 I2C LCD (address 0x27)
- Buzzer (active)
- 3x LEDs (Green, Yellow, Red) + 220Ω resistors
- 2x resistors for voltage divider (1kΩ and 2kΩ recommended) on HC-SR04 Echo line

## Wiring Table

| Component | Pin | ESP32 GPIO | Notes |
|---|---|---|---|
| HC-SR04 | VCC | 5V (Vin) | Sensor requires 5V |
| HC-SR04 | GND | GND | Common ground |
| HC-SR04 | Trig | GPIO 5 | Digital output from ESP32 |
| HC-SR04 | Echo | GPIO 18 | **Via voltage divider** (5V → ~3.3V) |
| Buzzer | + | GPIO 19 | Active buzzer, direct drive |
| Buzzer | - | GND | |
| LED Green | Anode (+) | GPIO 25 | Through 220Ω resistor |
| LED Yellow | Anode (+) | GPIO 26 | Through 220Ω resistor |
| LED Red | Anode (+) | GPIO 27 | Through 220Ω resistor |
| All LED cathodes | - | GND | |
| LCD (I2C) | VCC | 5V (Vin) | |
| LCD (I2C) | GND | GND | |
| LCD (I2C) | SDA | GPIO 21 | Default ESP32 I2C data |
| LCD (I2C) | SCL | GPIO 22 | Default ESP32 I2C clock |

## Voltage Divider for HC-SR04 Echo Pin

The HC-SR04 Echo pin outputs 5V, but ESP32 GPIOs are only 3.3V tolerant. A simple two-resistor divider protects the ESP32:

```
HC-SR04 Echo ---[1kΩ]---+---[2kΩ]--- GND
                          |
                       ESP32 GPIO18
```

This drops the 5V signal to approximately 3.3V (5V × 2kΩ / (1kΩ + 2kΩ) = 3.33V).

## Connection Diagram (text form)

```
                +---------------------+
                |        ESP32        |
                |                      |
   HC-SR04 ---- | GPIO5  (Trig)        |
   (via divider)| GPIO18 (Echo)        |
                |                      |
   Buzzer ----- | GPIO19               |
                |                      |
   LED Green--- | GPIO25               |
   LED Yellow-- | GPIO26               |
   LED Red ---- | GPIO27               |
                |                      |
   LCD I2C ----| GPIO21 (SDA)         |
              ----| GPIO22 (SCL)         |
                |                      |
                | 5V (Vin)  GND        |
                +---------------------+
                     |          |
        Powers HC-SR04 + LCD   Common ground for all components
```

## Power Supply

- USB 5V (from computer or wall adapter) powers the ESP32 board, which also supplies 5V (Vin) and 3.3V rails for peripherals.
- For battery-powered field deployment, use a 5V power bank or a Li-ion battery + boost converter, plus a low-power sleep mode in firmware to extend battery life.

## Simulating without hardware

See `circuit_diagram/WOKWI_SETUP.md` to build and run this exact circuit in the free [Wokwi](https://wokwi.com) online simulator, using the provided `circuit_diagram/wokwi_diagram.json`.
