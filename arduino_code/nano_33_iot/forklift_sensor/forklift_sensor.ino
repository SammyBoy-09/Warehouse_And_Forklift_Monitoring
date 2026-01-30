/*
 * Arduino Nano 33 IoT - Forklift Monitoring System
 * 
 * Features:
 * - WiFi connectivity
 * - Accelerometer for vibration detection
 * - GPS data forwarding (from external GPS module)
 * - MQTT and REST API communication
 * 
 * Connections:
 * - GPS Module: RX->TX1, TX->RX1 (Serial1)
 * - Built-in IMU (LSM6DS3) for accelerometer
 */

#include <WiFiNINA.h>
#include <ArduinoMqttClient.h>
#include <Arduino_LSM6DS3.h>
#include <ArduinoJson.h>
#include <TinyGPS++.h>

// WiFi credentials
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// MQTT Broker settings
const char* mqtt_broker = "192.168.1.100";  // Raspberry Pi IP
const int mqtt_port = 1883;

// Forklift configuration
const char* forklift_id = "forklift_1";

// REST API endpoint
const char* api_host = "192.168.1.100";  // Raspberry Pi IP
const int api_port = 5000;

// Objects
WiFiClient wifiClient;
MqttClient mqttClient(wifiClient);
TinyGPSPlus gps;

// Timing
unsigned long lastSensorRead = 0;
unsigned long lastGPSRead = 0;
unsigned long lastStatusUpdate = 0;
const long sensorInterval = 500;    // Read accelerometer every 500ms
const long gpsInterval = 2000;      // Read GPS every 2 seconds
const long statusInterval = 5000;   // Send status every 5 seconds

// State
bool isLifting = false;
float batteryLevel = 100.0;

void setup() {
  Serial.begin(9600);
  Serial1.begin(9600);  // GPS module
  
  // Wait for serial
  while (!Serial && millis() < 5000);
  
  Serial.println("Forklift Monitoring System Starting...");
  
  // Initialize IMU
  if (!IMU.begin()) {
    Serial.println("Failed to initialize IMU!");
    while (1);
  }
  
  Serial.println("IMU initialized!");
  
  // Connect to WiFi
  connectWiFi();
  
  // Connect to MQTT
  connectMQTT();
  
  Serial.println("System Ready!");
}

void loop() {
  // Maintain MQTT connection
  if (!mqttClient.connected()) {
    connectMQTT();
  }
  mqttClient.poll();
  
  unsigned long currentMillis = millis();
  
  // Read accelerometer
  if (currentMillis - lastSensorRead >= sensorInterval) {
    lastSensorRead = currentMillis;
    readAccelerometer();
  }
  
  // Read GPS
  if (currentMillis - lastGPSRead >= gpsInterval) {
    lastGPSRead = currentMillis;
    readGPS();
  }
  
  // Send status update
  if (currentMillis - lastStatusUpdate >= statusInterval) {
    lastStatusUpdate = currentMillis;
    sendStatusUpdate();
  }
  
  // Feed GPS parser with data from Serial1
  while (Serial1.available() > 0) {
    gps.encode(Serial1.read());
  }
}

void connectWiFi() {
  Serial.print("Connecting to WiFi: ");
  Serial.println(ssid);
  
  while (WiFi.begin(ssid, password) != WL_CONNECTED) {
    Serial.print(".");
    delay(1000);
  }
  
  Serial.println("\nWiFi connected!");
  Serial.print("IP address: ");
  Serial.println(WiFi.localIP());
}

void connectMQTT() {
  Serial.print("Connecting to MQTT broker: ");
  Serial.println(mqtt_broker);
  
  if (!mqttClient.connect(mqtt_broker, mqtt_port)) {
    Serial.print("MQTT connection failed! Error code: ");
    Serial.println(mqttClient.connectError());
    delay(5000);
    return;
  }
  
  Serial.println("Connected to MQTT broker!");
}

void readAccelerometer() {
  float x, y, z;
  
  if (IMU.accelerationAvailable()) {
    IMU.readAcceleration(x, y, z);
    
    // Calculate magnitude
    float magnitude = sqrt(x*x + y*y + z*z);
    
    // Send via MQTT
    String topic = String("warehouse/forklift/") + forklift_id + "/vibration";
    
    StaticJsonDocument<200> doc;
    doc["forklift_id"] = forklift_id;
    doc["accel_x"] = x;
    doc["accel_y"] = y;
    doc["accel_z"] = z;
    doc["timestamp"] = millis();
    
    String jsonString;
    serializeJson(doc, jsonString);
    
    mqttClient.beginMessage(topic);
    mqttClient.print(jsonString);
    mqttClient.endMessage();
    
    // Debug
    if (magnitude > 5.0) {
      Serial.print("High vibration detected! Magnitude: ");
      Serial.println(magnitude);
    }
  }
}

void readGPS() {
  if (gps.location.isValid()) {
    String topic = String("warehouse/forklift/") + forklift_id + "/gps";
    
    StaticJsonDocument<300> doc;
    doc["forklift_id"] = forklift_id;
    doc["latitude"] = gps.location.lat();
    doc["longitude"] = gps.location.lng();
    doc["altitude"] = gps.altitude.meters();
    doc["speed"] = gps.speed.kmph();
    doc["heading"] = gps.course.deg();
    doc["accuracy"] = gps.hdop.hdop();
    
    // Add WiFi positioning for indoor tracking
    JsonObject wifi_pos = doc.createNestedObject("wifi_position");
    wifi_pos["rssi"] = WiFi.RSSI();
    wifi_pos["bssid"] = WiFi.BSSIDstr();
    wifi_pos["ssid"] = WiFi.SSID();
    
    String jsonString;
    serializeJson(doc, jsonString);
    
    mqttClient.beginMessage(topic);
    mqttClient.print(jsonString);
    mqttClient.endMessage();
    
    Serial.print("GPS: ");
    Serial.print(gps.location.lat(), 6);
    Serial.print(", ");
    Serial.println(gps.location.lng(), 6);
  }
}

void sendStatusUpdate() {
  String topic = String("warehouse/forklift/") + forklift_id + "/data";
  
  // Simulate battery drain (for testing)
  batteryLevel -= 0.01;
  if (batteryLevel < 0) batteryLevel = 100.0;
  
  StaticJsonDocument<200> doc;
  doc["forklift_id"] = forklift_id;
  doc["status"] = "active";
  doc["battery_level"] = batteryLevel;
  doc["is_lifting"] = isLifting;
  doc["timestamp"] = millis();
  
  String jsonString;
  serializeJson(doc, jsonString);
  
  mqttClient.beginMessage(topic);
  mqttClient.print(jsonString);
  mqttClient.endMessage();
  
  Serial.println("Status update sent");
}

// Function to send REST API request (alternative to MQTT)
void sendRESTUpdate(String endpoint, String jsonData) {
  WiFiClient client;
  
  if (client.connect(api_host, api_port)) {
    client.println("POST " + endpoint + " HTTP/1.1");
    client.println("Host: " + String(api_host));
    client.println("Content-Type: application/json");
    client.print("Content-Length: ");
    client.println(jsonData.length());
    client.println();
    client.println(jsonData);
    
    Serial.println("REST request sent to: " + endpoint);
    
    // Wait for response
    while (client.connected() && !client.available()) {
      delay(1);
    }
    
    // Read response
    while (client.available()) {
      String line = client.readStringUntil('\n');
      Serial.println(line);
    }
    
    client.stop();
  } else {
    Serial.println("Connection to API failed");
  }
}
