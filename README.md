# Warehouse & Forklift Monitoring System 🏭

A comprehensive IoT solution for real-time warehouse and forklift monitoring using Raspberry Pi, Arduino Nano 33 IoT, ESP32-CAM, and various sensors.

## 📋 Table of Contents

- [Features](#features)
- [System Architecture](#system-architecture)
- [Hardware Requirements](#hardware-requirements)
- [Software Stack](#software-stack)
- [Installation](#installation)
  - [Raspberry Pi Backend Setup](#raspberry-pi-backend-setup)
  - [Arduino Nano 33 IoT Setup](#arduino-nano-33-iot-setup)
  - [ESP32-CAM Setup](#esp32-cam-setup)
- [Hardware Integration](#hardware-integration)
- [API Testing](#api-testing)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [Project Structure](#project-structure)
- [Contributing](#contributing)
- [License](#license)

## ✨ Features

- **Real-time Monitoring**
  - Temperature and humidity tracking (DHT11)
  - GPS location tracking for forklifts
  - Vibration monitoring (MPU6050)
  - Load detection via ESP32-CAM (optional YOLOv8)

- **Backend Services**
  - RESTful API (Flask)
  - MQTT broker integration (Mosquitto)
  - WebSocket for real-time updates
  - SQLite database for data persistence

- **Alerts & Notifications**
  - Temperature/humidity threshold alerts
  - High vibration warnings
  - Real-time dashboard updates

- **Inventory Management**
  - Track warehouse inventory
  - Monitor forklift activity
  - Historical data analysis

## 🏗️ System Architecture

```
┌─────────────────┐     MQTT      ┌──────────────────┐
│  Arduino Nano   │──────────────▶│                  │
│   33 IoT        │               │  Raspberry Pi    │
│  (DHT11, GPS,   │               │  (Backend)       │
│   MPU6050)      │               │                  │
└─────────────────┘               │  - Flask API     │
                                  │  - Mosquitto     │
┌─────────────────┐               │  - SQLite DB     │
│   ESP32-CAM     │──────────────▶│  - WebSocket     │
│  (Load Detection│    MQTT       │                  │
│   via YOLOv8)   │               └──────────────────┘
└─────────────────┘                        │
                                           │ HTTP/WS
                                           ▼
                                  ┌──────────────────┐
                                  │   Web Dashboard  │
                                  │  (Browser-based) │
                                  └──────────────────┘
```

## 🔧 Hardware Requirements

### Raspberry Pi 4 (Backend Server)
- Raspberry Pi 4 Model B (2GB+ RAM)
- MicroSD card (16GB+)
- Power supply (5V 3A)
- **Optional:** DHT11 temperature/humidity sensor

### Arduino Nano 33 IoT (Forklift Sensor)
- Arduino Nano 33 IoT
- DHT11 temperature/humidity sensor
- MPU6050 accelerometer/gyroscope
- GPS module (Neo-6M or similar)
- USB cable for programming

### ESP32-CAM (Camera Module)
- ESP32-CAM board
- FTDI programmer (for initial upload)
- Power supply (5V)
- OV2640 camera (included with ESP32-CAM)

### Additional Components
- Breadboards and jumper wires
- Resistors (if needed for sensors)
- Power supplies for each device

## 💻 Software Stack

### Backend (Raspberry Pi)
- **OS:** Raspberry Pi OS (Debian Trixie)
- **Python:** 3.13
- **Framework:** Flask 3.1.2
- **Database:** SQLite 3 with Peewee ORM
- **MQTT:** Mosquitto 2.0
- **WebSocket:** Flask-SocketIO 5.3.5
- **Optional:** YOLOv8 (ultralytics) for image processing

### Arduino/ESP32
- **Arduino IDE:** 1.8+ or 2.0+
- **Libraries:**
  - WiFiNINA (Arduino Nano 33 IoT)
  - PubSubClient (MQTT)
  - DHT sensor library
  - MPU6050 library
  - TinyGPSPlus
  - ArduinoJson

## 📦 Installation

### Prerequisites

1. **Windows PC** (for development)
2. **Raspberry Pi 4** with Raspberry Pi OS installed
3. **Network connectivity** between Windows PC and Raspberry Pi

### Raspberry Pi Backend Setup

#### 1. Update System Packages

```bash
sudo apt update
sudo apt upgrade -y
```

#### 2. Install System Dependencies

```bash
# Python and development tools
sudo apt install -y python3 python3-pip python3-venv git

# System packages for Python libraries
sudo apt install -y python3-flask python3-numpy python3-opencv python3-pil

# MQTT broker
sudo apt install -y mosquitto mosquitto-clients

# Enable Mosquitto on boot
sudo systemctl enable mosquitto
```

#### 3. Configure Mosquitto

```bash
# Create config for anonymous access (for testing)
echo -e "listener 1883\nallow_anonymous true" | sudo tee /etc/mosquitto/conf.d/local.conf

# Restart Mosquitto
sudo systemctl restart mosquitto

# Test MQTT
mosquitto_pub -h localhost -t test -m "hello"
mosquitto_sub -h localhost -t test -v
```

#### 4. Clone Repository

```bash
cd ~
git clone https://github.com/SammyBoy-09/Warehouse_And_Forklift_Monitoring.git
cd Warehouse_And_Forklift_Monitoring
```

#### 5. Install Python Dependencies

```bash
# Navigate to backend directory
cd backend

# Install required packages
pip3 install --break-system-packages flask flask-cors flask-socketio python-socketio paho-mqtt peewee python-dotenv python-dateutil
```

#### 6. Create Environment Configuration

```bash
# Create .env file
cat > .env << 'EOF'
# Flask Configuration
SECRET_KEY=your-secret-key-here
FLASK_DEBUG=True
HOST=0.0.0.0
PORT=5000

# Database
DATABASE=warehouse_iot.db

# MQTT Configuration
MQTT_BROKER=localhost
MQTT_PORT=1883

# Alert Thresholds
TEMP_MIN=15
TEMP_MAX=30
HUMIDITY_MIN=30
HUMIDITY_MAX=70
VIBRATION_THRESHOLD=5.0
EOF
```

#### 7. Initialize Database and Start Server

```bash
# Run the server (will auto-create database)
python3 run.py
```

You should see:
```
✓ SQLite database initialized: warehouse_iot.db
Starting Warehouse IoT Server on 0.0.0.0:5000
MQTT Broker: localhost:1883
Database: SQLite (warehouse_iot.db)

Server ready! Dashboard will receive real-time updates via WebSocket.
 * Running on http://192.168.X.X:5000
```

#### 8. Optional: Install YOLOv8 for Image Processing

```bash
# Only if you want ESP32-CAM load detection
sudo pip3 install --break-system-packages ultralytics
```

#### 9. Optional: Create Systemd Service (Auto-start on Boot)

```bash
sudo nano /etc/systemd/system/warehouse-iot.service
```

Add:
```ini
[Unit]
Description=Warehouse IoT Backend
After=network.target mosquitto.service

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/Warehouse_And_Forklift_Monitoring/backend
Environment="PATH=/usr/bin"
ExecStart=/usr/bin/python3 /home/pi/Warehouse_And_Forklift_Monitoring/backend/run.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable warehouse-iot
sudo systemctl start warehouse-iot
sudo systemctl status warehouse-iot
```

### Arduino Nano 33 IoT Setup

#### 1. Install Arduino IDE

Download from [arduino.cc](https://www.arduino.cc/en/software)

#### 2. Install Board Support

1. Open Arduino IDE
2. Go to **Tools → Board → Boards Manager**
3. Search for "Arduino SAMD Boards (32-bits ARM Cortex-M0+)"
4. Install the package

#### 3. Install Required Libraries

Go to **Sketch → Include Library → Manage Libraries**, then install:

- `WiFiNINA` by Arduino
- `PubSubClient` by Nick O'Leary
- `DHT sensor library` by Adafruit
- `Adafruit Unified Sensor`
- `MPU6050` by Electronic Cats
- `TinyGPSPlus` by Mikal Hart
- `ArduinoJson` by Benoit Blanchon

#### 4. Configure and Upload Code

1. Open `arduino_code/forklift_sensor/forklift_sensor.ino`
2. Update WiFi and MQTT settings:

```cpp
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* mqtt_server = "RASPBERRY_PI_IP_ADDRESS"; // e.g., "192.168.1.100"
```

3. Select board: **Tools → Board → Arduino SAMD Boards → Arduino Nano 33 IoT**
4. Select port: **Tools → Port → COM_X (Arduino Nano 33 IoT)**
5. Click **Upload** ✓

### ESP32-CAM Setup

#### 1. Install ESP32 Board Support

1. Go to **File → Preferences**
2. Add to "Additional Board Manager URLs":
   ```
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
3. Go to **Tools → Board → Boards Manager**
4. Search "ESP32" and install "ESP32 by Espressif Systems"

#### 2. Install Required Libraries

- `PubSubClient`
- `ArduinoJson`

#### 3. Configure and Upload Code

1. Open `arduino_code/camera_client/camera_client.ino`
2. Update settings:

```cpp
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* mqtt_server = "RASPBERRY_PI_IP_ADDRESS";
```

3. **Important:** Connect FTDI programmer:
   - FTDI TX → ESP32 RX
   - FTDI RX → ESP32 TX
   - FTDI GND → ESP32 GND
   - FTDI 5V → ESP32 5V
   - Connect GPIO0 to GND (for programming mode)

4. Select board: **Tools → Board → ESP32 Arduino → AI Thinker ESP32-CAM**
5. Select port and upload
6. After upload, disconnect GPIO0 from GND and press RESET

## 🔌 Hardware Integration

### Arduino Nano 33 IoT Wiring

#### DHT11 Temperature/Humidity Sensor
```
DHT11 VCC  → Arduino 3.3V
DHT11 GND  → Arduino GND
DHT11 DATA → Arduino D2
```

#### MPU6050 Accelerometer/Gyroscope
```
MPU6050 VCC → Arduino 3.3V
MPU6050 GND → Arduino GND
MPU6050 SDA → Arduino A4 (SDA)
MPU6050 SCL → Arduino A5 (SCL)
```

#### GPS Module (Neo-6M)
```
GPS VCC → Arduino 3.3V
GPS GND → Arduino GND
GPS TX  → Arduino RX (Serial1)
GPS RX  → Arduino TX (Serial1)
```

### ESP32-CAM Wiring

The ESP32-CAM has a built-in camera. For power:
```
5V  → External 5V power supply
GND → Power supply GND
```

**Note:** ESP32-CAM requires stable 5V power. USB power may be insufficient.

### Raspberry Pi DHT11 (Optional)

If connecting DHT11 directly to Raspberry Pi:
```
DHT11 VCC  → RPi 3.3V (Pin 1)
DHT11 GND  → RPi GND (Pin 6)
DHT11 DATA → RPi GPIO4 (Pin 7)
```

Install library:
```bash
sudo pip3 install --break-system-packages --global-option=build_ext --global-option="--force-pi" Adafruit-DHT
```

## 🧪 API Testing

### Health Check

```bash
curl http://RASPBERRY_PI_IP:5000/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "database": "connected",
  "mqtt": "connected",
  "timestamp": "2026-01-30T10:00:00"
}
```

### Get All Sensors

```bash
curl http://RASPBERRY_PI_IP:5000/api/sensors
```

### Get Current Environment Data

```bash
curl http://RASPBERRY_PI_IP:5000/api/sensors/environment/current
```

### Test MQTT Publishing

From Windows (if mosquitto-clients installed):
```bash
mosquitto_pub -h RASPBERRY_PI_IP -t warehouse/environment/data -m "{\"temperature\":25.5,\"humidity\":60.2,\"sensor_id\":\"DHT11_01\"}"
```

From Raspberry Pi:
```bash
mosquitto_pub -h localhost -t warehouse/forklift/FL001/data -m "{\"forklift_id\":\"FL001\",\"temperature\":28.3,\"humidity\":55.0}"
```

### Subscribe to MQTT Topics

```bash
# Subscribe to all warehouse topics
mosquitto_sub -h RASPBERRY_PI_IP -t warehouse/# -v

# Subscribe to specific forklift
mosquitto_sub -h RASPBERRY_PI_IP -t warehouse/forklift/FL001/# -v
```

### Available API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | System health check |
| GET | `/api/sensors` | List all sensors |
| GET | `/api/sensors/environment/current` | Current environment data |
| GET | `/api/sensors/environment/history` | Historical environment data |
| GET | `/api/forklifts` | List all forklifts |
| GET | `/api/forklifts/<id>` | Get specific forklift data |
| GET | `/api/forklifts/<id>/location` | Get forklift GPS location |
| GET | `/api/forklifts/<id>/vibration` | Get vibration data |
| GET | `/api/inventory` | Get inventory items |
| POST | `/api/inventory` | Add inventory item |
| PUT | `/api/inventory/<id>` | Update inventory item |
| DELETE | `/api/inventory/<id>` | Delete inventory item |

See [API_TESTING.md](API_TESTING.md) for complete API documentation.

## ⚙️ Configuration

### Environment Variables (.env)

```bash
# Flask Configuration
SECRET_KEY=your-secret-key-here          # Change in production
FLASK_DEBUG=True                          # Set to False in production
HOST=0.0.0.0                             # Listen on all interfaces
PORT=5000                                # Server port

# Database
DATABASE=warehouse_iot.db                # SQLite database file

# MQTT Configuration
MQTT_BROKER=localhost                    # MQTT broker address
MQTT_PORT=1883                           # MQTT broker port
MQTT_USERNAME=                           # Optional: MQTT username
MQTT_PASSWORD=                           # Optional: MQTT password

# MQTT Topics
MQTT_TOPIC_FORKLIFT=warehouse/forklift/+/data
MQTT_TOPIC_WAREHOUSE=warehouse/environment/data
MQTT_TOPIC_CAMERA=warehouse/forklift/+/image
MQTT_TOPIC_GPS=warehouse/forklift/+/gps
MQTT_TOPIC_VIBRATION=warehouse/forklift/+/vibration

# Alert Thresholds
TEMP_MIN=15                              # Minimum temperature (°C)
TEMP_MAX=30                              # Maximum temperature (°C)
HUMIDITY_MIN=30                          # Minimum humidity (%)
HUMIDITY_MAX=70                          # Maximum humidity (%)
VIBRATION_THRESHOLD=5.0                  # Vibration alert threshold

# Image Processing (Optional)
YOLO_MODEL=yolov8n.pt                   # YOLOv8 model file
UPLOAD_FOLDER=uploads/images             # Image storage directory
MAX_CONTENT_LENGTH=16777216              # Max upload size (16MB)
```

### MQTT Topics Structure

```
warehouse/
├── environment/data              # Warehouse DHT11 data
├── forklift/
│   ├── FL001/
│   │   ├── data                 # DHT11 + forklift status
│   │   ├── gps                  # GPS location
│   │   ├── vibration            # MPU6050 data
│   │   └── image                # ESP32-CAM images
│   ├── FL002/
│   │   └── ...
│   └── ...
```

## 🐛 Troubleshooting

### Backend Issues

#### MQTT Connection Refused
```bash
# Check Mosquitto status
sudo systemctl status mosquitto

# Check if listening on port 1883
sudo ss -tlnp | grep 1883

# View Mosquitto logs
sudo tail -f /var/log/mosquitto/mosquitto.log

# Restart Mosquitto
sudo systemctl restart mosquitto
```

#### Database Errors
```bash
# Check database file permissions
ls -l warehouse_iot.db

# Delete and reinitialize database
rm warehouse_iot.db
python3 run.py
```

#### Port 5000 Already in Use
```bash
# Find and kill process using port 5000
sudo lsof -t -i:5000 | xargs sudo kill -9

# Or use different port in .env
PORT=5001
```

### Arduino Issues

#### Upload Failed
- Ensure correct board is selected
- Check COM port is correct
- Try pressing RESET button before upload
- Check USB cable (use data cable, not charge-only)

#### WiFi Connection Failed
- Verify SSID and password
- Check 2.4GHz WiFi (Arduino Nano 33 IoT doesn't support 5GHz)
- Ensure network allows IoT devices

#### MQTT Connection Failed
- Verify Raspberry Pi IP address
- Check firewall settings
- Test with `mosquitto_pub` from another device
- Ensure Mosquitto allows anonymous connections (for testing)

### ESP32-CAM Issues

#### Upload Failed
- Connect GPIO0 to GND during upload
- Use external 5V power supply (not USB)
- Select correct board: AI Thinker ESP32-CAM
- Use lower baud rate: 115200

#### Camera Not Working
- Check camera cable connection
- Verify camera is properly seated
- Try reinitializing with `camera_init()` in code

#### Brownout Detector
- ESP32-CAM requires stable 5V power
- Use external power supply with adequate current (>500mA)
- Add capacitors if power supply is noisy

## 📁 Project Structure

```
Warehouse_And_Forklift_Monitoring/
├── backend/                      # Flask backend
│   ├── app/
│   │   ├── __init__.py          # Flask app factory
│   │   ├── config.py            # Configuration
│   │   ├── models.py            # SQLite/Peewee models
│   │   ├── routes/              # API endpoints
│   │   │   ├── sensor_routes.py
│   │   │   ├── forklift_routes.py
│   │   │   ├── inventory_routes.py
│   │   │   └── ...
│   │   └── services/            # Business logic
│   │       ├── mqtt_service.py  # MQTT client
│   │       ├── image_processor.py  # YOLOv8 processing
│   │       ├── alert_service.py
│   │       └── websocket_service.py
│   ├── run.py                   # Entry point
│   ├── requirements.txt         # Python dependencies
│   └── .env                     # Environment config
│
├── arduino_code/
│   ├── forklift_sensor/         # Arduino Nano 33 IoT code
│   │   └── forklift_sensor.ino
│   └── camera_client/           # ESP32-CAM code
│       └── camera_client.ino
│
├── raspberry_pi/
│   └── dht11_sensor.py          # Optional RPi DHT11 reader
│
├── test_backend.py              # Backend unit tests
├── .gitignore
└── README.md                    # This file
```

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/AmazingFeature`
3. Commit your changes: `git commit -m 'Add some AmazingFeature'`
4. Push to the branch: `git push origin feature/AmazingFeature`
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For issues, questions, or contributions:
- **GitHub Issues:** [Create an issue](https://github.com/SammyBoy-09/Warehouse_And_Forklift_Monitoring/issues)
- **Discussions:** [GitHub Discussions](https://github.com/SammyBoy-09/Warehouse_And_Forklift_Monitoring/discussions)

## 🎯 Roadmap

- [ ] Web dashboard frontend (React)
- [ ] Mobile app (React Native)
- [ ] Enhanced YOLOv8 training for specific loads
- [ ] Predictive maintenance alerts
- [ ] Integration with warehouse management systems
- [ ] Historical analytics and reporting
- [ ] Multi-warehouse support

## 🙏 Acknowledgments

- Flask documentation and community
- Mosquitto MQTT broker
- Arduino and ESP32 communities
- Ultralytics YOLOv8 team
- All open-source library contributors

---

**Built with ❤️ for Industrial IoT**
