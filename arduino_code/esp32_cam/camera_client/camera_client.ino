/*
 * ESP32-CAM - Camera Module for Forklift Load Detection
 * 
 * Features:
 * - Capture images on trigger
 * - Send images to Raspberry Pi via MQTT (base64) or HTTP POST
 * - Manual trigger via button or automatic periodic capture
 * 
 * Connections:
 * - Trigger button: GPIO 13
 * - LED indicator: Built-in GPIO 33
 * 
 * Board: ESP32-CAM (AI-Thinker)
 */

#include <WiFi.h>
#include <PubSubClient.h>
#include "esp_camera.h"
#include <base64.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

// WiFi credentials
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// MQTT Broker
const char* mqtt_server = "192.168.1.100";  // Raspberry Pi IP
const int mqtt_port = 1883;

// REST API
const char* api_url = "http://192.168.1.100:5000/api/forklift/forklift_1/image";

// Forklift ID
const char* forklift_id = "forklift_1";

// Trigger button
const int BUTTON_PIN = 13;
const int LED_PIN = 33;

// Camera pins for AI-Thinker ESP32-CAM
#define PWDN_GPIO_NUM     32
#define RESET_GPIO_NUM    -1
#define XCLK_GPIO_NUM      0
#define SIOD_GPIO_NUM     26
#define SIOC_GPIO_NUM     27
#define Y9_GPIO_NUM       35
#define Y8_GPIO_NUM       34
#define Y7_GPIO_NUM       39
#define Y6_GPIO_NUM       36
#define Y5_GPIO_NUM       21
#define Y4_GPIO_NUM       19
#define Y3_GPIO_NUM       18
#define Y2_GPIO_NUM        5
#define VSYNC_GPIO_NUM    25
#define HREF_GPIO_NUM     23
#define PCLK_GPIO_NUM     22

WiFiClient espClient;
PubSubClient mqtt(espClient);

bool captureRequested = false;
unsigned long lastCapture = 0;
const long captureInterval = 30000;  // Auto-capture every 30 seconds

void setup() {
  Serial.begin(115200);
  Serial.println("ESP32-CAM Forklift Load Detection");
  
  // Setup pins
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  
  // Connect to WiFi
  connectWiFi();
  
  // Initialize camera
  if (initCamera()) {
    Serial.println("Camera initialized successfully");
  } else {
    Serial.println("Camera initialization failed!");
    while (1);
  }
  
  // Connect to MQTT
  mqtt.setServer(mqtt_server, mqtt_port);
  mqtt.setBufferSize(65536);  // Increase buffer for images
  connectMQTT();
  
  Serial.println("System ready! Press button to capture image.");
}

void loop() {
  // Maintain MQTT connection
  if (!mqtt.connected()) {
    connectMQTT();
  }
  mqtt.loop();
  
  // Check button
  if (digitalRead(BUTTON_PIN) == LOW) {
    delay(50);  // Debounce
    if (digitalRead(BUTTON_PIN) == LOW) {
      captureRequested = true;
      while (digitalRead(BUTTON_PIN) == LOW);  // Wait for release
    }
  }
  
  // Auto-capture
  unsigned long currentMillis = millis();
  if (currentMillis - lastCapture >= captureInterval) {
    captureRequested = true;
  }
  
  // Capture and send image
  if (captureRequested) {
    captureRequested = false;
    lastCapture = millis();
    captureAndSendImage();
  }
}

void connectWiFi() {
  Serial.print("Connecting to WiFi: ");
  Serial.println(ssid);
  
  WiFi.begin(ssid, password);
  
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  
  Serial.println("\nWiFi connected!");
  Serial.print("IP address: ");
  Serial.println(WiFi.localIP());
}

void connectMQTT() {
  while (!mqtt.connected()) {
    Serial.print("Connecting to MQTT...");
    
    if (mqtt.connect("ESP32CAM_Client")) {
      Serial.println("connected");
    } else {
      Serial.print("failed, rc=");
      Serial.print(mqtt.state());
      Serial.println(" retrying in 5 seconds");
      delay(5000);
    }
  }
}

bool initCamera() {
  camera_config_t config;
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;
  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;
  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;
  config.pin_sscb_sda = SIOD_GPIO_NUM;
  config.pin_sscb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;
  config.xclk_freq_hz = 20000000;
  config.pixel_format = PIXFORMAT_JPEG;
  
  // Image quality settings
  if (psramFound()) {
    config.frame_size = FRAMESIZE_SVGA;  // 800x600
    config.jpeg_quality = 10;  // 0-63, lower is better quality
    config.fb_count = 2;
  } else {
    config.frame_size = FRAMESIZE_VGA;  // 640x480
    config.jpeg_quality = 12;
    config.fb_count = 1;
  }
  
  // Initialize camera
  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("Camera init failed with error 0x%x", err);
    return false;
  }
  
  return true;
}

void captureAndSendImage() {
  digitalWrite(LED_PIN, HIGH);
  Serial.println("Capturing image...");
  
  // Capture photo
  camera_fb_t * fb = esp_camera_fb_get();
  if (!fb) {
    Serial.println("Camera capture failed");
    digitalWrite(LED_PIN, LOW);
    return;
  }
  
  Serial.printf("Image captured: %d bytes\n", fb->len);
  
  // Send via MQTT (base64 encoded)
  sendViaMQTT(fb);
  
  // Alternative: Send via HTTP POST
  // sendViaHTTP(fb);
  
  // Release frame buffer
  esp_camera_fb_return(fb);
  
  digitalWrite(LED_PIN, LOW);
  Serial.println("Image sent successfully");
}

void sendViaMQTT(camera_fb_t * fb) {
  String topic = String("warehouse/forklift/") + forklift_id + "/image";
  
  // Encode image to base64
  String encoded = base64::encode(fb->buf, fb->len);
  
  // Create JSON payload
  StaticJsonDocument<200> doc;
  doc["forklift_id"] = forklift_id;
  doc["image"] = encoded;
  doc["size"] = fb->len;
  doc["width"] = fb->width;
  doc["height"] = fb->height;
  doc["timestamp"] = millis();
  
  String jsonString;
  serializeJson(doc, jsonString);
  
  // Publish to MQTT
  if (mqtt.publish(topic.c_str(), jsonString.c_str())) {
    Serial.println("Image published via MQTT");
  } else {
    Serial.println("MQTT publish failed");
  }
}

void sendViaHTTP(camera_fb_t * fb) {
  HTTPClient http;
  
  http.begin(api_url);
  http.addHeader("Content-Type", "image/jpeg");
  http.addHeader("X-Forklift-ID", forklift_id);
  
  int httpResponseCode = http.POST(fb->buf, fb->len);
  
  if (httpResponseCode > 0) {
    String response = http.getString();
    Serial.println("HTTP Response code: " + String(httpResponseCode));
    Serial.println(response);
  } else {
    Serial.println("HTTP POST failed");
  }
  
  http.end();
}
