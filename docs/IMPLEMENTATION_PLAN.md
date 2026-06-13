# Implementation Plan (10 Phases)

## Phase 1: Environment Setup
**Objective:** Prepare development tools for both hardware and simulation tracks.
**Tasks:**
- Install Arduino IDE + ESP32 board package (hardware track)
- Install Python 3.10+, create virtual environment, `pip install -r requirements.txt` (simulation track)
- Clone/initialize the GitHub repository with the folder structure
**Expected Output:** Working IDE/terminal, repo cloned, dependencies installed.
**Common Mistakes:** Forgetting to install ESP32 board URLs in Arduino IDE preferences; using a Python version <3.8 (f-strings/typing issues).

## Phase 2: Sensor Setup
**Objective:** Wire and test the HC-SR04 ultrasonic sensor (hardware) or initialize the sensor simulator (software).
**Tasks:**
- Wire HC-SR04 Trig/Echo to ESP32 GPIOs with a voltage divider on Echo
- OR initialize `BinSensorSimulator` and print test readings
**Expected Output:** Raw distance readings (cm) printed to Serial Monitor / console.
**Common Mistakes:** Not using a voltage divider on Echo (can damage ESP32 GPIO over time); reversing Trig/Echo pins.

## Phase 3: Distance Measurement
**Objective:** Reliably compute distance from sensor pulse timing.
**Tasks:**
- Implement `pulseIn()` timing → distance formula (hardware)
- Implement `read_distance()` with noise simulation (software)
**Expected Output:** Stable distance values within expected bin range (0-100 cm).
**Common Mistakes:** Forgetting the `/2` in the distance formula (echo travels there AND back); not handling sensor timeout (returns 0).

## Phase 4: Fill Level Calculation
**Objective:** Convert distance into a meaningful fill percentage.
**Tasks:**
- Implement `calculate_fill_percent()` using `(bin_height - distance) / bin_height * 100`
- Clamp values between 0-100%
**Expected Output:** Correct percentage for known test distances (e.g., distance=0 → 100%, distance=bin_height → 0%).
**Common Mistakes:** Inverting the formula (gives 100% when empty); not clamping out-of-range sensor noise.

## Phase 5: Alert Logic
**Objective:** Classify bin status and trigger alerts.
**Tasks:**
- Implement threshold-based status classification (EMPTY/HALF-FULL/FULL)
- Drive LED/buzzer (hardware) or print alert messages (software)
**Expected Output:** Correct status labels and alert triggers at threshold boundaries.
**Common Mistakes:** Using `>` instead of `>=` at threshold boundaries causing off-by-one misclassification; alert spam (no debounce) — handled here by only checking on each reading cycle.

## Phase 6: Dashboard Integration
**Objective:** Push data to a cloud dashboard for remote visibility.
**Tasks:**
- Create ThingSpeak channel with 4 fields
- Implement HTTP GET upload (ESP32 `HTTPClient` or Python `requests`)
**Expected Output:** New entries appearing on the ThingSpeak channel with correct field values.
**Common Mistakes:** Exceeding ThingSpeak's 15-second rate limit; sending data before Wi-Fi connects; wrong API key (read vs write key confusion).

## Phase 7: Waste Collection Notification
**Objective:** Notify operations teams when collection is needed.
**Tasks:**
- Configure ThingSpeak React (or Blynk Automation) to trigger on Field 4 = 1
- Test by simulating a "full" reading
**Expected Output:** Email/notification received when bin is FULL.
**Common Mistakes:** Setting condition on the wrong field; React not enabled/saved properly.

## Phase 8: Data Logging
**Objective:** Persist every reading for historical analysis.
**Tasks:**
- Implement `DataLogger` to append rows to `data/bin_readings.csv`
- Verify header row is written once
**Expected Output:** Growing CSV file with timestamp, distance, fill %, status, alert columns.
**Common Mistakes:** Re-writing the header on every run (duplicate headers); not creating the `data/` directory if missing.

## Phase 9: Visualization
**Objective:** Turn raw data into charts and reports for presentation.
**Tasks:**
- Generate `fill_trend.png` and `status_pie.png` with matplotlib
- Generate `waste_bin_report.csv` and `.pdf` with reportlab
**Expected Output:** PNG charts and a polished PDF report in `outputs/` and `reports/`.
**Common Mistakes:** Running matplotlib without `Agg` backend on headless systems (crashes); empty CSV causing chart generation to fail — handle with a guard.

## Phase 10: GitHub Upload
**Objective:** Publish the project as a professional, placement-ready portfolio piece.
**Tasks:**
- Initialize git, create `.gitignore` (exclude generated data/outputs if desired, or include sample data for demo)
- Write README, add screenshots, commit in logical stages
- Push to GitHub, add topics/tags and description
**Expected Output:** Public repository with clear README, working code, and visual proof.
**Common Mistakes:** Committing one giant "final code" commit (looks like no iterative work); forgetting to add a license; broken image links in README (use relative paths from repo root).
