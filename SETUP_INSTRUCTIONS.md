# Quick Setup Guide - Warehouse IoT System

## 🚀 Quick Start

### Step 1: Raspberry Pi Setup (5 minutes)

```bash
# On your Windows PC, copy setup script to RPi
scp raspberry_pi/setup_raspberry_pi.sh pi@<YOUR_RPI_IP>:~/

# SSH into Raspberry Pi
ssh pi@<YOUR_RPI_IP>

# Run setup script
chmod +x setup_raspberry_pi.sh
sudo ./setup_raspberry_pi.sh

# Note the IP address shown at the end!
```

### Step 2: Deploy Backend to RPi (5 minutes)

```bash
# On Windows PC, zip the backend folder
# Upload to RPi

# On RPi:
cd /home/pi
unzip warehouse_iot.zip
cd warehouse_iot

# Install dependencies globally
sudo pip3 install -r requirements.txt

# Create .env file
cp .env.example .env
nano .env  # Update settings if needed

# Test run
python3 run.py
```

### Step 3: Configure Arduino Nano 33 IoT (10 minutes)

**Libraries to Install** (via Arduino IDE Library Manager):
- WiFiNINA
- ArduinoMqttClient  
- Arduino_LSM6DS3
- ArduinoJson
- TinyGPS++

**Update Code:**
1. Open `arduino_code/nano_33_iot/forklift_sensor/forklift_sensor.ino`
2. Change these lines:
```cpp
const char* ssid = "YOUR_WIFI_SSID";           // Your WiFi name
const char* password = "YOUR_WIFI_PASSWORD";   // Your WiFi password
const char* mqtt_broker = "192.168.1.100";     // RPi IP address
const char* api_host = "192.168.1.100";        // RPi IP address
```

**Hardware Connections:**
- GPS Module TX → Arduino RX1 (Pin 0)
- GPS Module RX → Arduino TX1 (Pin 1)
- GPS Module VCC → 3.3V
- GPS Module GND → GND

**Upload:**
1. Connect Arduino Nano 33 IoT via USB
2. Select Board: "Arduino Nano 33 IoT"
3. Select Port
4. Upload sketch

### Step 4: Configure ESP32-CAM (10 minutes)

**Libraries to Install:**
- ESP32 Board Support (via Board Manager)
- PubSubClient
- ArduinoJson
- base64 (by Densaugeo)

**Update Code:**
1. Open `arduino_code/esp32_cam/camera_client/camera_client.ino`
2. Change these lines:
```cpp
const char* ssid = "YOUR_WIFI_SSID";           // Your WiFi name
const char* password = "YOUR_WIFI_PASSWORD";   // Your WiFi password
const char* mqtt_server = "192.168.1.100";     // RPi IP address
const char* api_url = "http://192.168.1.100:5000/api/forklift/forklift_1/image";
```

**Hardware Connections:**
- Button (optional): GPIO 13 → GND (with 10K pull-up)

**Upload:**
1. Use FTDI programmer or ESP32-CAM-MB programmer board
2. Select Board: "AI Thinker ESP32-CAM"
3. Hold GPIO 0 to GND while uploading
4. Upload sketch
5. Remove GPIO 0 connection and press reset

### Step 5: Connect DHT11 to Raspberry Pi (5 minutes)

**Hardware Connections:**
```
DHT11 Sensor → Raspberry Pi
VCC  → Pin 1 (3.3V)
GND  → Pin 6 (GND)
DATA → Pin 7 (GPIO 4)
```

**Start DHT11 Service:**
```bash
# On Raspberry Pi
sudo systemctl start dht11-sensor
sudo systemctl status dht11-sensor

# View sensor data
sudo journalctl -u dht11-sensor -f
```

## ✅ Testing

### Test 1: Check Services Running
```bash
# On Raspberry Pi
sudo systemctl status mongod        # MongoDB
sudo systemctl status mosquitto     # MQTT
sudo systemctl status warehouse-iot # Flask server

# Check Flask API
curl http://localhost:5000/health
```

### Test 2: Test MQTT
```bash
# Terminal 1: Subscribe to all messages
mosquitto_sub -h localhost -t "warehouse/#" -v

# Terminal 2: Publish test data
mosquitto_pub -h localhost -t "warehouse/environment/data" \
  -m '{"temperature":25.5,"humidity":60.0,"sensor_id":"warehouse_main"}'

# You should see the message in Terminal 1
```

### Test 3: Test REST API
```bash
# Get dashboard data
curl http://localhost:5000/api/analytics/dashboard | jq

# Add test sensor data
curl -X POST http://localhost:5000/api/sensors/environment \
  -H "Content-Type: application/json" \
  -d '{"temperature":24.5,"humidity":55.0}' | jq
```

### Test 4: Arduino Connectivity
1. Open Arduino Serial Monitor (115200 baud)
2. Should see:
   - "WiFi connected!"
   - "Connected to MQTT broker!"
   - "Status update sent"
   - GPS coordinates (if GPS has fix)

### Test 5: ESP32-CAM Functionality
1. Press capture button (if connected)
2. Check Raspberry Pi logs: `sudo journalctl -u warehouse-iot -f`
3. Should see: "Image processed: X items detected"

## 📊 Access Dashboard Data

### Via Command Line:
```bash
# Current warehouse conditions
curl http://<RPI_IP>:5000/api/sensors/environment/current

# Forklift status
curl http://<RPI_IP>:5000/api/forklift/

# Dashboard overview
curl http://<RPI_IP>:5000/api/analytics/dashboard
```

### Via Web Browser:
```
http://<RPI_IP>:5000/api/analytics/dashboard
```

### Via MongoDB:
```bash
mongosh
> use warehouse_iot
> db.warehouse_sensors.find().sort({timestamp:-1}).limit(5)
> db.forklifts.find()
> db.forklift_locations.find().sort({timestamp:-1}).limit(10)
```

## 🔧 Troubleshooting

### Arduino can't connect to WiFi
- Double-check SSID and password
- Ensure 2.4GHz WiFi (not 5GHz)
- Check WiFi signal strength

### Arduino can't connect to MQTT
- Verify Raspberry Pi IP address
- Test MQTT: `mosquitto_sub -h <RPI_IP> -t "test"`
- Check firewall: `sudo ufw status`

### DHT11 not reading
- Check wiring (VCC, GND, DATA)
- Run test: `python3 raspberry_pi/dht11_sensor.py`
- If simulation mode, library not installed

### ESP32-CAM not capturing
- Check if camera initialized (Serial Monitor)
- Press reset button
- Check if button is connected correctly

### MongoDB connection failed
- Check status: `sudo systemctl status mongod`
- Restart: `sudo systemctl restart mongod`

### Flask server not starting
- Check logs: `sudo journalctl -u warehouse-iot -f`
- Check port 5000: `sudo netstat -tulpn | grep 5000`
- Test manually: `python run.py`

## 📈 Next Steps

1. **Create React Dashboard** (frontend)
2. **Test with real forklift** movements
3. **Calibrate** GPS and WiFi positioning
4. **Tune** image detection thresholds
5. **Add** more inventory items
6. **Configure** alert notifications

## 🌐 Network Configuration

All devices should be on the same network:

```
Raspberry Pi:    192.168.1.100 (example)
Arduino Nano:    192.168.1.101 (gets DHCP)
ESP32-CAM:       192.168.1.102 (gets DHCP)
Your PC:         192.168.1.xxx
```

## 📱 API Endpoints Summary

```
GET  /                                       → System info
GET  /health                                 → Health check

GET  /api/sensors/environment/current       → Latest temp/humidity
GET  /api/sensors/environment/history       → History
POST /api/sensors/environment               → Add reading

GET  /api/forklift/                         → All forklifts
GET  /api/forklift/<id>/location/current    → Current position
GET  /api/forklift/<id>/location/track      → Path history
POST /api/forklift/<id>/location            → Add location
POST /api/forklift/<id>/vibration           → Add vibration

GET  /api/inventory/                        → All items
POST /api/inventory/                        → Create item
GET  /api/inventory/transactions            → Transactions

GET  /api/analytics/dashboard               → Dashboard data
GET  /api/analytics/activity                → Activity summary
```

## 🔐 Security Notes

For production deployment:
- Change SECRET_KEY in .env
- Enable MongoDB authentication
- Use MQTT with username/password
- Add API authentication
- Use HTTPS with nginx reverse proxy
- Restrict MongoDB/MQTT ports

## 📞 Support

Check logs for debugging:
```bash
# Flask server
sudo journalctl -u warehouse-iot -f

# DHT11 sensor
sudo journalctl -u dht11-sensor -f

# MQTT messages
mosquitto_sub -h localhost -t "warehouse/#" -v

# MongoDB
mongosh
> use warehouse_iot
> db.getCollectionNames()
```

## ⚡ Performance Tips

1. **Use SSD** instead of SD card for RPi database
2. **Reduce ESP32-CAM** image quality/size if needed
3. **Adjust** MQTT publish intervals based on needs
4. **Enable** data retention policies (already configured)
5. **Monitor** RPi temperature: `vcgencmd measure_temp`

---

**You're all set!** The backend is ready to receive data from all IoT devices and serve it to your React dashboard. 🎉
