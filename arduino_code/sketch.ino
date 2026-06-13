/*
  ================================================================
  Smart Waste Management & Bin Level Detection System
  ESP32 Firmware (HC-SR04 + ThingSpeak)
  ================================================================

  WHAT THIS CODE DOES:
  1. Reads distance from HC-SR04 ultrasonic sensor
  2. Converts distance -> Fill Percentage of the bin
  3. Classifies bin status: EMPTY / HALF-FULL / FULL
  4. Drives LEDs + Buzzer for local alerts
  5. Displays status on a 16x2 I2C LCD
  6. Sends data to ThingSpeak cloud dashboard over WiFi

  HARDWARE WIRING (see circuit_diagram/ for full details):
    HC-SR04  TRIG -> GPIO 5
    HC-SR04  ECHO -> GPIO 18 (use voltage divider to step down to 3.3V)
    Buzzer        -> GPIO 19
    Green LED     -> GPIO 25
    Yellow LED    -> GPIO 26
    Red LED       -> GPIO 27
    LCD (I2C)     -> SDA = GPIO 21, SCL = GPIO 22 (default ESP32 I2C pins)

  LIBRARIES NEEDED (Install via Arduino Library Manager):
    - WiFi.h            (built-in for ESP32)
    - HTTPClient.h      (built-in for ESP32)
    - LiquidCrystal_I2C (by Frank de Brabander)

  ================================================================
*/

#include <WiFi.h>
#include <HTTPClient.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

// ---------------- USER CONFIGURATION ----------------
const char* WIFI_SSID     = "Wokwi-GUEST";  // Wokwi's virtual WiFi - has real internet access
const char* WIFI_PASSWORD = "";             // No password needed for Wokwi-GUEST

// ThingSpeak settings
const char* THINGSPEAK_API_KEY = "YOUR_WRITE_API_KEY";  // Channel Write API Key
const char* THINGSPEAK_SERVER  = "http://api.thingspeak.com/update";

// Bin physical configuration
const float BIN_HEIGHT_CM = 100.0;   // Total height of the bin (sensor to bottom)
const float FULL_THRESHOLD = 85.0;   // % fill considered "FULL"
const float HALF_THRESHOLD = 50.0;   // % fill considered "HALF-FULL"

// Pin definitions
const int TRIG_PIN   = 5;
const int ECHO_PIN   = 18;
const int BUZZER_PIN = 19;
const int LED_GREEN  = 25;
const int LED_YELLOW = 26;
const int LED_RED    = 27;
// Note: GPIO 21 (SDA) and GPIO 22 (SCL) are reserved for the I2C LCD.
// LEDs use 25/26/27 to avoid conflicting with the I2C bus.

// Timing
const unsigned long SEND_INTERVAL_MS = 20000; // ThingSpeak free tier: min 15s between updates
unsigned long lastSendTime = 0;

// Tracks whether the bin was already FULL on the previous reading,
// so we only send alert=1 on the RISING EDGE (first time it becomes full).
// This prevents ThingSpeak React from emailing repeatedly while full.
bool wasFull = false;

// LCD setup (address 0x27 is common; use I2C scanner sketch if unsure)
LiquidCrystal_I2C lcd(0x27, 16, 2);

// ---------------- SETUP ----------------
void setup() {
  Serial.begin(115200);

  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_GREEN, OUTPUT);
  pinMode(LED_YELLOW, OUTPUT);
  pinMode(LED_RED, OUTPUT);

  digitalWrite(BUZZER_PIN, LOW);

  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("Smart Waste Bin");
  lcd.setCursor(0, 1);
  lcd.print("Initializing...");

  connectWiFi();
  delay(1500);
  lcd.clear();
}

// ---------------- MAIN LOOP ----------------
void loop() {
  float distance = readDistanceCM();
  float fillPercent = calculateFillPercent(distance);
  String status = getBinStatus(fillPercent);

  updateIndicators(fillPercent, status);
  updateLCD(distance, fillPercent, status);

  Serial.print("Distance: "); Serial.print(distance); Serial.print(" cm | ");
  Serial.print("Fill: "); Serial.print(fillPercent); Serial.print("% | ");
  Serial.println("Status: " + status);

  // Send to ThingSpeak every SEND_INTERVAL_MS
  if (millis() - lastSendTime >= SEND_INTERVAL_MS) {
    sendToThingSpeak(distance, fillPercent, status);
    lastSendTime = millis();
  }

  delay(2000); // Sensor read interval
}

// ---------------- WIFI ----------------
void connectWiFi() {
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Connecting to WiFi");
  int retries = 0;
  while (WiFi.status() != WL_CONNECTED && retries < 20) {
    delay(500);
    Serial.print(".");
    retries++;
  }
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\nWiFi connected!");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\nWiFi connection failed. Running in offline mode.");
  }
}

// ---------------- SENSOR READING ----------------
// Sends an ultrasonic pulse and measures the time for echo to return.
// Distance (cm) = (Time * Speed of Sound) / 2
float readDistanceCM() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  long duration = pulseIn(ECHO_PIN, HIGH, 30000); // 30ms timeout (~5m max range)
  if (duration == 0) {
    return BIN_HEIGHT_CM; // Treat as "empty" if no echo received (sensor error)
  }

  float distance = duration * 0.0343 / 2.0; // Speed of sound = 343 m/s = 0.0343 cm/us
  if (distance > BIN_HEIGHT_CM) distance = BIN_HEIGHT_CM;
  if (distance < 0) distance = 0;
  return distance;
}

// ---------------- FILL PERCENTAGE CALCULATION ----------------
// If distance == BIN_HEIGHT_CM -> bin is empty (0%)
// If distance == 0 -> bin is completely full (100%)
float calculateFillPercent(float distanceCM) {
  float fill = ((BIN_HEIGHT_CM - distanceCM) / BIN_HEIGHT_CM) * 100.0;
  if (fill < 0) fill = 0;
  if (fill > 100) fill = 100;
  return fill;
}

// ---------------- STATUS CLASSIFICATION ----------------
String getBinStatus(float fillPercent) {
  if (fillPercent >= FULL_THRESHOLD) return "FULL";
  if (fillPercent >= HALF_THRESHOLD) return "HALF-FULL";
  return "EMPTY";
}

// ---------------- LOCAL INDICATORS (LED + Buzzer) ----------------
void updateIndicators(float fillPercent, String status) {
  digitalWrite(LED_GREEN, LOW);
  digitalWrite(LED_YELLOW, LOW);
  digitalWrite(LED_RED, LOW);
  digitalWrite(BUZZER_PIN, LOW);

  if (status == "EMPTY") {
    digitalWrite(LED_GREEN, HIGH);
  } else if (status == "HALF-FULL") {
    digitalWrite(LED_YELLOW, HIGH);
  } else if (status == "FULL") {
    digitalWrite(LED_RED, HIGH);
    // Beep buzzer 3 times to alert
    for (int i = 0; i < 3; i++) {
      digitalWrite(BUZZER_PIN, HIGH);
      delay(150);
      digitalWrite(BUZZER_PIN, LOW);
      delay(150);
    }
  }
}

// ---------------- LCD DISPLAY ----------------
void updateLCD(float distance, float fillPercent, String status) {
  lcd.setCursor(0, 0);
  lcd.print("Fill: ");
  lcd.print((int)fillPercent);
  lcd.print("%   ");

  lcd.setCursor(0, 1);
  lcd.print("Status: ");
  lcd.print(status);
  lcd.print("   ");
}

// ---------------- CLOUD UPLOAD (THINGSPEAK) ----------------
void sendToThingSpeak(float distance, float fillPercent, String status) {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi not connected. Skipping upload.");
    return;
  }

  HTTPClient http;

  // ThingSpeak field mapping:
  // field1 = Distance (cm)
  // field2 = Fill Percentage
  // field3 = Bin Status (numeric: 0=Empty, 1=Half, 2=Full)
  // field4 = Alert Status (1 = Alert Triggered, 0 = Normal)

  int statusCode = (status == "FULL") ? 2 : (status == "HALF-FULL") ? 1 : 0;

  // Rising-edge alert: only flag alert=1 the first time the bin becomes FULL.
  bool isFull = (status == "FULL");
  int alertCode = (isFull && !wasFull) ? 1 : 0;
  wasFull = isFull;

  String url = String(THINGSPEAK_SERVER) +
               "?api_key=" + THINGSPEAK_API_KEY +
               "&field1=" + String(distance) +
               "&field2=" + String(fillPercent) +
               "&field3=" + String(statusCode) +
               "&field4=" + String(alertCode);

  http.begin(url);
  int httpCode = http.GET();

  if (httpCode > 0) {
    Serial.println("ThingSpeak update sent. Response: " + String(httpCode));
  } else {
    Serial.println("Error sending data to ThingSpeak.");
  }
  http.end();
}
