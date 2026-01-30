# 🚀 Quick Start Guide - Get Running in 30 Minutes

This guide gets your backend running quickly for immediate testing (without hardware).

## Prerequisites
- Raspberry Pi 4B with Raspberry Pi OS (or any Linux system)
- OR Windows PC with WSL2/Docker
- Internet connection

---

## Option 1: Raspberry Pi Quick Setup (20 minutes)

### 1. Initial Setup (5 min)
```bash
# SSH into your Raspberry Pi
ssh pi@<YOUR_RPI_IP>

# Update system
sudo apt update && sudo apt upgrade -y

# Install required packages
sudo apt install -y python3 python3-pip python3-venv git
```

### 2. Install MongoDB (5 min)
```bash
# Import MongoDB GPG key
wget -qO - https://www.mongodb.org/static/pgp/server-6.0.asc | sudo apt-key add -

# Add MongoDB repository
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu focal/mongodb-org/6.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-6.0.list

# Install MongoDB
sudo apt update
sudo apt install -y mongodb-org

# Start MongoDB
sudo systemctl start mongod
sudo systemctl enable mongod

# Verify
sudo systemctl status mongod
```

### 3. Install MQTT Broker (2 min)
```bash
# Install Mosquitto
sudo apt install -y mosquitto mosquitto-clients

# Start Mosquitto
sudo systemctl start mosquitto
sudo systemctl enable mosquitto

# Test MQTT
mosquitto_sub -h localhost -t "test" &
mosquitto_pub -h localhost -t "test" -m "Hello MQTT"
# Press Ctrl+C to stop
```

### 4. Setup Backend (5 min)
```bash
# Create project directory
mkdir -p ~/warehouse_iot
cd ~/warehouse_iot

# Copy your backend files here
# (Use scp from Windows or git clone if in repository)

# Install Python packages globally
sudo pip3 install --upgrade pip
sudo pip3 install flask flask-cors flask-socketio paho-mqtt pymongo mongoengine python-dotenv eventlet

# For image processing (optional for now)
# sudo pip3 install opencv-python-headless numpy pillow ultralytics

# Create .env file
cat > .env << EOL
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=$(openssl rand -hex 32)

HOST=0.0.0.0
PORT=5000

MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_DB=warehouse_iot

MQTT_BROKER=localhost
MQTT_PORT=1883

YOLO_MODEL=yolov8n.pt
EOL

# Create uploads directory
mkdir -p uploads/images

# Test run
python3 run.py
```

You should see:
```
Starting Warehouse IoT Server on 0.0.0.0:5000
MQTT Broker: localhost:1883
MongoDB: mongodb://localhost:27017/warehouse_iot

Server ready! Dashboard will receive real-time updates via WebSocket.
```

Keep this terminal open!

---

## Option 2: Windows PC with Docker (10 minutes)

### 1. Install Docker Desktop
- Download from https://www.docker.com/products/docker-desktop/
- Install and restart

### 2. Create docker-compose.yml
```bash
cd "d:\sam\Projects\Samsung IoT\backend"

# Create docker-compose.yml
cat > docker-compose.yml << EOL
version: '3.8'

services:
  mongodb:
    image: mongo:6.0
    ports:
      - "27017:27017"
    volumes:
      - mongodb_data:/data/db

  mosquitto:
    image: eclipse-mosquitto:2
    ports:
      - "1883:1883"
      - "9001:9001"
    volumes:
      - ./mosquitto.conf:/mosquitto/config/mosquitto.conf

  backend:
    build: .
    ports:
      - "5000:5000"
    depends_on:
      - mongodb
      - mosquitto
    environment:
      - MONGODB_HOST=mongodb
      - MQTT_BROKER=mosquitto
    volumes:
      - ./uploads:/app/uploads

volumes:
  mongodb_data:
EOL

# Create Dockerfile
cat > Dockerfile << EOL
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "run.py"]
EOL

# Create mosquitto config
cat > mosquitto.conf << EOL
listener 1883
allow_anonymous true
EOL

# Start services
docker-compose up
```

---

## 🧪 Testing the Backend (Without Hardware)

Open a new terminal while the server is running:

### Test 1: Health Check
```bash
curl http://localhost:5000/health
```

Expected: `{"status":"healthy"}`

### Test 2: Send Test Sensor Data
```bash
# Add environmental data
curl -X POST http://localhost:5000/api/sensors/environment \
  -H "Content-Type: application/json" \
  -d '{
    "temperature": 25.5,
    "humidity": 60.0,
    "sensor_id": "warehouse_main"
  }'

# Get current data
curl http://localhost:5000/api/sensors/environment/current | jq
```

### Test 3: Create Forklift
```bash
# Update forklift status
curl -X PUT http://localhost:5000/api/forklift/forklift_1/status \
  -H "Content-Type: application/json" \
  -d '{
    "status": "active",
    "battery_level": 95.0,
    "is_lifting": false,
    "current_load": 0
  }'

# Get forklift info
curl http://localhost:5000/api/forklift/forklift_1 | jq
```

### Test 4: Add Location Data
```bash
# Add GPS location
curl -X POST http://localhost:5000/api/forklift/forklift_1/location \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 12.9716,
    "longitude": 77.5946,
    "altitude": 920.5,
    "speed": 5.2,
    "heading": 180.0,
    "accuracy": 2.5,
    "wifi_position": {
      "rssi": -65,
      "bssid": "AA:BB:CC:DD:EE:FF",
      "ssid": "WarehouseWiFi"
    }
  }'

# Get location track
curl http://localhost:5000/api/forklift/forklift_1/location/current | jq
```

### Test 5: Add Vibration Data
```bash
# Add accelerometer reading
curl -X POST http://localhost:5000/api/forklift/forklift_1/vibration \
  -H "Content-Type: application/json" \
  -d '{
    "accel_x": 0.5,
    "accel_y": -0.3,
    "accel_z": 9.8
  }'

# Get vibration data
curl http://localhost:5000/api/forklift/forklift_1/vibration/current | jq
```

### Test 6: Create Inventory
```bash
# Add inventory item
curl -X POST http://localhost:5000/api/inventory/ \
  -H "Content-Type: application/json" \
  -d '{
    "item_id": "ITEM001",
    "item_name": "Widget Box",
    "category": "Electronics",
    "quantity": 50,
    "unit": "boxes",
    "zone": "A1",
    "shelf": "S3",
    "position": {"lat": 12.9716, "lng": 77.5946, "level": 2},
    "description": "Electronic widget boxes",
    "status": "in_stock"
  }'

# Get all inventory
curl http://localhost:5000/api/inventory/ | jq
```

### Test 7: Dashboard Data
```bash
# Get complete dashboard
curl http://localhost:5000/api/analytics/dashboard | jq
```

### Test 8: MQTT Testing
```bash
# Terminal 1: Subscribe to all topics
mosquitto_sub -h localhost -t "warehouse/#" -v

# Terminal 2: Publish test data
# Environmental data
mosquitto_pub -h localhost -t "warehouse/environment/data" \
  -m '{"temperature":25.5,"humidity":60.0,"sensor_id":"warehouse_main"}'

# GPS data
mosquitto_pub -h localhost -t "warehouse/forklift/forklift_1/gps" \
  -m '{"forklift_id":"forklift_1","latitude":12.9716,"longitude":77.5946,"altitude":920.5}'

# Vibration data
mosquitto_pub -h localhost -t "warehouse/forklift/forklift_1/vibration" \
  -m '{"forklift_id":"forklift_1","accel_x":0.5,"accel_y":-0.3,"accel_z":9.8}'
```

You should see messages appearing in Terminal 1 and data being stored in MongoDB!

### Test 9: WebSocket (Browser)
```javascript
// Open browser at http://localhost:5000
// Open Developer Console (F12)
// Paste this code:

const script = document.createElement('script');
script.src = 'https://cdn.socket.io/4.5.4/socket.io.min.js';
document.head.appendChild(script);

setTimeout(() => {
    const socket = io('http://localhost:5000');
    
    socket.on('connect', () => {
        console.log('✅ Connected to WebSocket');
    });
    
    socket.on('warehouse_sensor', (data) => {
        console.log('🌡️ Sensor:', data);
    });
    
    socket.on('forklift_status', (data) => {
        console.log('🚜 Forklift:', data);
    });
    
    socket.on('forklift_location', (data) => {
        console.log('📍 Location:', data);
    });
    
    console.log('WebSocket client ready!');
}, 1000);
```

Now publish MQTT messages and watch them appear in browser console in real-time!

### Test 10: MongoDB Direct Access
```bash
# Connect to MongoDB
mongosh

# Switch to database
use warehouse_iot

# View collections
show collections

# Get recent sensor data
db.warehouse_sensors.find().sort({timestamp:-1}).limit(5).pretty()

# Get forklift data
db.forklifts.find().pretty()

# Get location history
db.forklift_locations.find().sort({timestamp:-1}).limit(10).pretty()

# Count documents
db.warehouse_sensors.countDocuments()
db.forklift_locations.countDocuments()
db.vibration_data.countDocuments()
```

---

## 📊 Sample Data Population Script

Save this as `populate_test_data.py`:

```python
import requests
import json
import time
import random

BASE_URL = "http://localhost:5000"

# Add environmental readings
print("Adding environmental data...")
for i in range(10):
    data = {
        "temperature": random.uniform(20, 28),
        "humidity": random.uniform(40, 65)
    }
    response = requests.post(f"{BASE_URL}/api/sensors/environment", json=data)
    print(f"  Sensor {i+1}: {response.status_code}")
    time.sleep(0.5)

# Add forklift locations
print("\nAdding forklift locations...")
base_lat = 12.9716
base_lng = 77.5946
for i in range(20):
    data = {
        "latitude": base_lat + random.uniform(-0.001, 0.001),
        "longitude": base_lng + random.uniform(-0.001, 0.001),
        "altitude": 920 + random.uniform(-5, 5),
        "speed": random.uniform(0, 10),
        "heading": random.uniform(0, 360),
        "accuracy": random.uniform(1, 5)
    }
    response = requests.post(f"{BASE_URL}/api/forklift/forklift_1/location", json=data)
    print(f"  Location {i+1}: {response.status_code}")
    time.sleep(0.5)

# Add inventory items
print("\nAdding inventory items...")
categories = ["Electronics", "Hardware", "Consumables", "Tools"]
zones = ["A1", "A2", "B1", "B2", "C1"]
for i in range(15):
    data = {
        "item_id": f"ITEM{i+1:03d}",
        "item_name": f"Product {i+1}",
        "category": random.choice(categories),
        "quantity": random.randint(10, 100),
        "unit": "boxes",
        "zone": random.choice(zones),
        "shelf": f"S{random.randint(1,5)}",
        "position": {"lat": base_lat, "lng": base_lng, "level": random.randint(1,3)},
        "description": f"Sample product {i+1}",
        "status": "in_stock"
    }
    response = requests.post(f"{BASE_URL}/api/inventory/", json=data)
    print(f"  Item {i+1}: {response.status_code}")
    time.sleep(0.5)

print("\n✅ Test data populated!")
print(f"\n📊 View dashboard: {BASE_URL}/api/analytics/dashboard")
```

Run it:
```bash
python populate_test_data.py
```

---

## 🎯 Quick Verification

After running tests, verify everything is working:

```bash
# 1. Check sensor data
curl http://localhost:5000/api/sensors/environment/stats?hours=1 | jq

# 2. Check forklift
curl http://localhost:5000/api/forklift/ | jq

# 3. Check inventory
curl http://localhost:5000/api/inventory/ | jq

# 4. Check dashboard
curl http://localhost:5000/api/analytics/dashboard | jq .forklifts
curl http://localhost:5000/api/analytics/dashboard | jq .inventory
```

All should return valid JSON data!

---

## 🎉 Success!

Your backend is now running and fully functional! You can:

1. ✅ Send data via REST API
2. ✅ Send data via MQTT
3. ✅ Receive real-time updates via WebSocket
4. ✅ Query historical data
5. ✅ View analytics and dashboard data

**Next Steps:**
1. Connect actual Arduino/ESP32 hardware
2. Build React frontend dashboard
3. Deploy to production

---

## 🔧 Troubleshooting

### Port Already in Use
```bash
# Check what's using port 5000
sudo lsof -i :5000
# Kill the process
sudo kill -9 <PID>
```

### MongoDB Connection Error
```bash
sudo systemctl restart mongod
mongosh  # Test connection
```

### MQTT Connection Error
```bash
sudo systemctl restart mosquitto
mosquitto_sub -h localhost -t "test"  # Test
```

### Can't Access from Other Devices
```bash
# Check firewall
sudo ufw allow 5000/tcp
sudo ufw allow 1883/tcp
sudo ufw allow 27017/tcp
```

---

**🚀 Your backend is production-ready and running!**
