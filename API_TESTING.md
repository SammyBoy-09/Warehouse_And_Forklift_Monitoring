# API Testing Collection
# Use with curl, Postman, or any REST client

# Base URL
# Replace <RPI_IP> with your Raspberry Pi IP address
BASE_URL="http://<RPI_IP>:5000"

## ======================
## Health Check
## ======================

# Check if server is running
curl $BASE_URL/health

# Get system info
curl $BASE_URL/


## ======================
## Warehouse Sensors (DHT11)
## ======================

# Get current temperature and humidity
curl $BASE_URL/api/sensors/environment/current

# Get last 24 hours of data
curl "$BASE_URL/api/sensors/environment/history?hours=24"

# Get statistics
curl "$BASE_URL/api/sensors/environment/stats?hours=24"

# Manually add sensor data (REST API)
curl -X POST $BASE_URL/api/sensors/environment \
  -H "Content-Type: application/json" \
  -d '{
    "temperature": 25.5,
    "humidity": 60.0,
    "sensor_id": "warehouse_main"
  }'


## ======================
## Forklift Management
## ======================

# Get all forklifts
curl $BASE_URL/api/forklift/

# Get specific forklift
curl $BASE_URL/api/forklift/forklift_1

# Update forklift status
curl -X PUT $BASE_URL/api/forklift/forklift_1/status \
  -H "Content-Type: application/json" \
  -d '{
    "status": "active",
    "battery_level": 85.5,
    "is_lifting": true,
    "current_load": 3
  }'


## ======================
## Location Tracking
## ======================

# Get current location
curl $BASE_URL/api/forklift/forklift_1/location/current

# Get location track (last 8 hours)
curl "$BASE_URL/api/forklift/forklift_1/location/track?hours=8"

# Add location data (REST API)
curl -X POST $BASE_URL/api/forklift/forklift_1/location \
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


## ======================
## Vibration Monitoring
## ======================

# Get current vibration data
curl $BASE_URL/api/forklift/forklift_1/vibration/current

# Get anomalies (last 24 hours)
curl "$BASE_URL/api/forklift/forklift_1/vibration/anomalies?hours=24"

# Add vibration data (REST API)
curl -X POST $BASE_URL/api/forklift/forklift_1/vibration \
  -H "Content-Type: application/json" \
  -d '{
    "accel_x": 0.5,
    "accel_y": -0.3,
    "accel_z": 9.8
  }'


## ======================
## Inventory Management
## ======================

# Get all inventory items
curl $BASE_URL/api/inventory/

# Get items by status
curl "$BASE_URL/api/inventory/?status=in_stock"

# Get items by zone
curl "$BASE_URL/api/inventory/?zone=A1"

# Get specific item
curl $BASE_URL/api/inventory/ITEM001

# Create new inventory item
curl -X POST $BASE_URL/api/inventory/ \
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

# Update inventory item
curl -X PUT $BASE_URL/api/inventory/ITEM001 \
  -H "Content-Type: application/json" \
  -d '{
    "quantity": 45,
    "status": "in_stock"
  }'

# Delete inventory item
curl -X DELETE $BASE_URL/api/inventory/ITEM001


## ======================
## Inventory Transactions
## ======================

# Get all transactions
curl $BASE_URL/api/inventory/transactions

# Get transactions by forklift
curl "$BASE_URL/api/inventory/transactions?forklift_id=forklift_1"

# Get transactions by type
curl "$BASE_URL/api/inventory/transactions?type=pickup"

# Create transaction
curl -X POST $BASE_URL/api/inventory/transactions \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "TXN20260130001",
    "item_id": "ITEM001",
    "forklift_id": "forklift_1",
    "transaction_type": "pickup",
    "quantity": 5,
    "from_location": {"lat": 12.9716, "lng": 77.5946},
    "to_location": {"lat": 12.9720, "lng": 77.5950},
    "detected_count": 5,
    "notes": "Moved to Zone B"
  }'


## ======================
## Analytics & Dashboard
## ======================

# Get complete dashboard data
curl $BASE_URL/api/analytics/dashboard

# Get activity summary (last 24 hours)
curl "$BASE_URL/api/analytics/activity?hours=24"

# Get forklift performance
curl "$BASE_URL/api/analytics/forklift/forklift_1/performance?hours=24"

# Get low stock items
curl "$BASE_URL/api/analytics/inventory/low-stock?threshold=10"


## ======================
## MQTT Testing Commands
## ======================

# Subscribe to all warehouse topics
mosquitto_sub -h <RPI_IP> -t "warehouse/#" -v

# Subscribe to specific topics
mosquitto_sub -h <RPI_IP> -t "warehouse/forklift/+/gps"
mosquitto_sub -h <RPI_IP> -t "warehouse/environment/data"

# Publish test environment data
mosquitto_pub -h <RPI_IP> -t "warehouse/environment/data" \
  -m '{"temperature":25.5,"humidity":60.0,"sensor_id":"warehouse_main"}'

# Publish test GPS data
mosquitto_pub -h <RPI_IP> -t "warehouse/forklift/forklift_1/gps" \
  -m '{"forklift_id":"forklift_1","latitude":12.9716,"longitude":77.5946,"altitude":920.5}'

# Publish test vibration data
mosquitto_pub -h <RPI_IP> -t "warehouse/forklift/forklift_1/vibration" \
  -m '{"forklift_id":"forklift_1","accel_x":0.5,"accel_y":-0.3,"accel_z":9.8}'


## ======================
## MongoDB Queries
## ======================

# Connect to MongoDB
mongosh

# Switch to database
use warehouse_iot

# View all collections
show collections

# Get latest sensor readings
db.warehouse_sensors.find().sort({timestamp:-1}).limit(5).pretty()

# Get forklift data
db.forklifts.find().pretty()

# Get recent locations
db.forklift_locations.find().sort({timestamp:-1}).limit(10).pretty()

# Get vibration anomalies
db.vibration_data.find({is_anomaly:true}).sort({timestamp:-1}).limit(10).pretty()

# Get inventory items
db.inventory.find().pretty()

# Get recent transactions
db.inventory_transactions.find().sort({timestamp:-1}).limit(10).pretty()

# Count documents
db.warehouse_sensors.countDocuments()
db.forklift_locations.countDocuments()


## ======================
## WebSocket Testing (Browser Console)
## ======================

/*
Open browser console at http://<RPI_IP>:5000
Paste this JavaScript:
*/

const socket = io('http://<RPI_IP>:5000');

socket.on('connect', () => {
    console.log('✅ Connected to WebSocket');
});

socket.on('warehouse_sensor', (data) => {
    console.log('🌡️ Warehouse Sensor:', data);
});

socket.on('forklift_status', (data) => {
    console.log('🚜 Forklift Status:', data);
});

socket.on('forklift_location', (data) => {
    console.log('📍 Forklift Location:', data);
});

socket.on('load_detection', (data) => {
    console.log('📦 Load Detected:', data);
});

socket.on('vibration_alert', (data) => {
    console.log('⚠️ Vibration Alert:', data);
});


## ======================
## System Status Commands
## ======================

# Check service status
sudo systemctl status warehouse-iot
sudo systemctl status dht11-sensor
sudo systemctl status mongod
sudo systemctl status mosquitto

# View logs
sudo journalctl -u warehouse-iot -f
sudo journalctl -u dht11-sensor -f

# Check open ports
sudo netstat -tulpn | grep -E '5000|1883|27017'

# Check Raspberry Pi temperature
vcgencmd measure_temp

# Check memory usage
free -h

# Check disk usage
df -h


## ======================
## Useful Aliases (add to ~/.bashrc)
## ======================

alias iot-status='sudo systemctl status warehouse-iot dht11-sensor mongod mosquitto'
alias iot-logs='sudo journalctl -u warehouse-iot -f'
alias iot-restart='sudo systemctl restart warehouse-iot dht11-sensor'
alias mqtt-sub='mosquitto_sub -h localhost -t "warehouse/#" -v'
alias iot-mongo='mongosh warehouse_iot'
