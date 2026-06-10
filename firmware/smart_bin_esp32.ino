#include <WiFi.h>
#include <PubSubClient.h>
#include "DHT.h"

// --- HARDWARE PIN CONFIGURATION ---
#define TRIG_PIN 5
#define ECHO_PIN 18
#define DHT_PIN 4
#define DHT_TYPE DHT11
#define LED_PIN 12
#define BUZZER_PIN 13

// --- SYSTEM CALIBRATION PARAMETERS ---
const float BIN_HEIGHT = 30.0;       // Total height of the dustbin in centimeters
const float ALERT_THRESHOLD = 80.0;  // Critical level threshold percentage (80%)
const unsigned long SEND_INTERVAL = 10000; // Telemetry interval in milliseconds (10s)

// --- NETWORK CREDENTIALS ---
const char* WIFI_SSID = "YOUR_WIFI_SSID";         // Replace with your local WiFi SSID
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"; // Replace with your local WiFi Password
const char* MQTT_BROKER = "broker.hivemq.com";    // Standard public MQTT Broker
const int MQTT_PORT = 1883;

// --- GLOBAL INSTANCES ---
WiFiClient espClient;
PubSubClient mqttClient(espClient);
DHT dht(DHT_PIN, DHT_TYPE);

unsigned long lastTelemetryTime = 0;

/**
 * @brief Setup local serial interface, GPIO states, and start network handshakes.
 */
void setup() {
  Serial.begin(115200);
  Serial.println("\n==================================================");
  Serial.println("  Smart Waste Management - ESP32 Firmware Starting ");
  Serial.println("==================================================");

  // Initialize GPIO Pins
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);

  // Initial indicator test (Self-Check on startup)
  digitalWrite(LED_PIN, HIGH);
  digitalWrite(BUZZER_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
  digitalWrite(BUZZER_PIN, LOW);

  // Start DHT Sensor
  dht.begin();

  // Initialize WiFi connection
  setupWiFi();

  // Configure MQTT client broker settings
  mqttClient.setServer(MQTT_BROKER, MQTT_PORT);
}

/**
 * @brief Establishes stable connection with the local WiFi network.
 */
void setupWiFi() {
  delay(10);
  Serial.print("Connecting to network SSID: ");
  Serial.println(WIFI_SSID);

  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\n[WiFi Network Status]: Connected successfully!");
  Serial.print("Local IP Address: ");
  Serial.println(WiFi.localIP());
}

/**
 * @brief Reconnects to the MQTT Broker if connection is dropped.
 */
void reconnectMQTT() {
  while (!mqttClient.connected()) {
    Serial.print("Attempting connection to MQTT Broker: ");
    Serial.println(MQTT_BROKER);

    // Create a unique client identifier based on MAC address
    String clientId = "SmartBinNode-" + String(WiFi.macAddress());

    if (mqttClient.connect(clientId.c_str())) {
      Serial.println("[MQTT Connection Status]: Connected to Broker!");
    } else {
      Serial.print("[MQTT Connection Status]: Failed, rc=");
      Serial.print(mqttClient.state());
      Serial.println(". Retrying connection in 5 seconds...");
      delay(5000);
    }
  }
}

/**
 * @brief Triggers ultrasonic sensor to measure distance to waste surface.
 * @return distance in centimeters.
 */
float readUltrasonicDistance() {
  // Clear the trigger pin
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);

  // Send a 10 microsecond HIGH pulse
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  // Read the echo pin travel time in microseconds
  long duration = pulseIn(ECHO_PIN, HIGH);

  // Calculate physical distance (Speed of sound is 0.0343 cm/microsecond)
  float distance = (duration * 0.0343) / 2.0;
  return distance;
}

/**
 * @brief Main execution loop handling real-time sensing, threshold alerts, and network telemetry.
 */
void loop() {
  // Ensure network stack is connected and active
  if (!mqttClient.connected()) {
    reconnectMQTT();
  }
  mqttClient.loop();

  unsigned long currentMillis = millis();

  // Execute telemetry push at every defined interval rate
  if (currentMillis - lastTelemetryTime >= SEND_INTERVAL) {
    lastTelemetryTime = currentMillis;

    // 1. Gather raw data metrics
    float distance = readUltrasonicDistance();
    
    // Constrain measurements to prevent logical errors outside bin boundaries
    if (distance > BIN_HEIGHT) distance = BIN_HEIGHT;
    if (distance < 2.0) distance = 2.0;

    // Calculate filled capacity percentage
    float fillPercentage = ((BIN_HEIGHT - distance) / BIN_HEIGHT) * 100.0;

    // Read ambient metrics from DHT11 sensor
    float temperature = dht.readTemperature();
    float humidity = dht.readHumidity();

    // Set fallback readings in case sensor wire is unplugged
    if (isnan(temperature) || isnan(humidity)) {
      temperature = 0.0;
      humidity = 0.0;
    }

    // Determine regional status
    String status = "Empty";
    if (fillPercentage >= 50.0 && fillPercentage < ALERT_THRESHOLD) {
      status = "Half Full";
    } else if (fillPercentage >= ALERT_THRESHOLD) {
      status = "CRITICAL - FULL";
    }

    // 2. Control Hardware Alert Indicators based on Threshold logic
    if (fillPercentage >= ALERT_THRESHOLD) {
      // Turn on high-frequency beep and solid Red LED indicator
      digitalWrite(LED_PIN, HIGH);
      digitalWrite(BUZZER_PIN, HIGH);
      mqttClient.publish("smartbin/alerts", "⚠️ ALERT: Smart Bin is overflow-critical! Schedule immediate collection.");
    } else {
      // Turn off indicators
      digitalWrite(LED_PIN, LOW);
      digitalWrite(BUZZER_PIN, LOW);
    }

    // 3. Serialize metrics to structured JSON payload string
    char payload[256];
    snprintf(payload, sizeof(payload),
             "{\"distance_cm\":%.2f,\"fill_percentage\":%.2f,\"temp_c\":%.2f,\"humidity_pct\":%.2f,\"status\":\"%s\",\"alert\":\"%s\"}",
             distance, fillPercentage, temperature, humidity, status.c_str(), (fillPercentage >= ALERT_THRESHOLD) ? "Yes" : "No");

    // Publish data telemetry payload package to MQTT channel
    Serial.print("Transmitting Payload: ");
    Serial.println(payload);
    mqttClient.publish("smartbin/telemetry", payload);
  }
}