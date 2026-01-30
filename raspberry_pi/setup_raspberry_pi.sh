#!/bin/bash

# Raspberry Pi Setup Script for Warehouse IoT System
# Run this script on your Raspberry Pi 4B

echo "========================================"
echo "Warehouse IoT System - Raspberry Pi Setup"
echo "========================================"

# Update system
echo "Updating system packages..."
sudo apt-get update
sudo apt-get upgrade -y

# Install Python and pip
echo "Installing Python dependencies..."
sudo apt-get install -y python3 python3-pip python3-venv

# Install MongoDB
echo "Installing MongoDB..."
wget -qO - https://www.mongodb.org/static/pgp/server-6.0.asc | sudo apt-key add -
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu focal/mongodb-org/6.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-6.0.list
sudo apt-get update
sudo apt-get install -y mongodb-org

# Start MongoDB
echo "Starting MongoDB..."
sudo systemctl start mongod
sudo systemctl enable mongod

# Install MQTT Broker (Mosquitto)
echo "Installing Mosquitto MQTT Broker..."
sudo apt-get install -y mosquitto mosquitto-clients

# Start Mosquitto
echo "Starting Mosquitto..."
sudo systemctl start mosquitto
sudo systemctl enable mosquitto

# Install OpenCV dependencies
echo "Installing OpenCV dependencies..."
sudo apt-get install -y libopencv-dev python3-opencv
sudo apt-get install -y libatlas-base-dev libjasper-dev libqtgui4 libqt4-test

# Install DHT11 sensor library
echo "Installing DHT11 sensor library..."
sudo pip3 install Adafruit-DHT RPi.GPIO

# Install Python packages globally
echo "Installing Python packages..."
sudo pip3 install --upgrade pip
sudo pip3 install flask flask-cors flask-socketio
sudo pip3 install paho-mqtt pymongo mongoengine
sudo pip3 install opencv-python-headless numpy pillow
sudo pip3 install ultralytics  # YOLOv8
sudo pip3 install python-dotenv requests eventlet

# Create project directory
echo "Creating project directory..."
cd /home/pi
mkdir -p warehouse_iot
cd warehouse_iot

# Download YOLOv8 model
echo "Downloading YOLOv8 model..."
python3 -c "from ultralytics import YOLO; model = YOLO('yolov8n.pt')"

# Create directories
echo "Creating project directories..."
mkdir -p uploads/images
mkdir -p logs

# Setup environment file
echo "Creating environment file..."
cat > .env << EOL
FLASK_ENV=production
FLASK_DEBUG=False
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

# Create systemd service for Flask app
echo "Creating systemd service..."
sudo bash -c 'cat > /etc/systemd/system/warehouse-iot.service << EOL
[Unit]
Description=Warehouse IoT Monitoring System
After=network.target mongod.service mosquitto.service

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/warehouse_iot
ExecStart=/usr/bin/python3 run.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOL'

# Create systemd service for DHT11 sensor
sudo bash -c 'cat > /etc/systemd/system/dht11-sensor.service << EOL
[Unit]
Description=DHT11 Temperature and Humidity Sensor
After=network.target warehouse-iot.service

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/warehouse_iot
ExecStart=/usr/bin/python3 raspberry_pi/dht11_sensor.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOL'

# Enable services
echo "Enabling services..."
sudo systemctl daemon-reload
# sudo systemctl enable warehouse-iot.service
# sudo systemctl enable dht11-sensor.service

# Configure firewall (if ufw is installed)
if command -v ufw &> /dev/null; then
    echo "Configuring firewall..."
    sudo ufw allow 5000/tcp   # Flask
    sudo ufw allow 1883/tcp   # MQTT
    sudo ufw allow 27017/tcp  # MongoDB
fi

# Get IP address
IP_ADDRESS=$(hostname -I | awk '{print $1}')

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "Raspberry Pi IP Address: $IP_ADDRESS"
echo ""
echo "Services:"
echo "  - Flask API: http://$IP_ADDRESS:5000"
echo "  - MQTT Broker: mqtt://$IP_ADDRESS:1883"
echo "  - MongoDB: mongodb://$IP_ADDRESS:27017"
echo ""
echo "To start the services:"
echo "  sudo systemctl start warehouse-iot"
echo "  sudo systemctl start dht11-sensor"
echo ""
echo "To check status:"
echo "  sudo systemctl status warehouse-iot"
echo "  sudo systemctl status dht11-sensor"
echo ""
echo "View logs:"
echo "  sudo journalctl -u warehouse-iot -f"
echo "  sudo journalctl -u dht11-sensor -f"
echo ""
echo "Update Arduino/ESP32 code with this IP: $IP_ADDRESS"
echo "========================================"
