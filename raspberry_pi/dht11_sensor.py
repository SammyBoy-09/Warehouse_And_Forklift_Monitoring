#!/usr/bin/env python3
"""
Raspberry Pi DHT11 Sensor Reader
Reads temperature and humidity from DHT11 sensor and sends to server
"""

import time
import json
import requests
import paho.mqtt.client as mqtt
from datetime import datetime

# Try to import DHT sensor library
try:
    import Adafruit_DHT
    DHT_AVAILABLE = True
except ImportError:
    print("Adafruit_DHT not installed. Running in simulation mode.")
    DHT_AVAILABLE = False
    import random

# Configuration
DHT_SENSOR = Adafruit_DHT.DHT11 if DHT_AVAILABLE else None
DHT_PIN = 4  # GPIO4 (Pin 7)

# Server configuration
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_TOPIC = "warehouse/environment/data"

REST_API_URL = "http://localhost:5000/api/sensors/environment"

# Sensor configuration
SENSOR_ID = "warehouse_main"
READ_INTERVAL = 5  # seconds

# MQTT client
mqtt_client = None


def setup_mqtt():
    """Setup MQTT client"""
    global mqtt_client
    
    mqtt_client = mqtt.Client(client_id="dht11_sensor")
    
    try:
        mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
        mqtt_client.loop_start()
        print(f"Connected to MQTT broker at {MQTT_BROKER}:{MQTT_PORT}")
        return True
    except Exception as e:
        print(f"Failed to connect to MQTT broker: {e}")
        return False


def read_sensor():
    """Read temperature and humidity from DHT11 sensor"""
    if DHT_AVAILABLE:
        humidity, temperature = Adafruit_DHT.read_retry(DHT_SENSOR, DHT_PIN)
        
        if humidity is not None and temperature is not None:
            return temperature, humidity
        else:
            print("Failed to read from DHT11 sensor")
            return None, None
    else:
        # Simulation mode
        temperature = random.uniform(20.0, 28.0)
        humidity = random.uniform(40.0, 65.0)
        print(f"[SIMULATION] Temp: {temperature:.1f}°C, Humidity: {humidity:.1f}%")
        return temperature, humidity


def send_via_mqtt(temperature, humidity):
    """Send data via MQTT"""
    try:
        payload = {
            "temperature": round(temperature, 2),
            "humidity": round(humidity, 2),
            "sensor_id": SENSOR_ID,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        mqtt_client.publish(MQTT_TOPIC, json.dumps(payload))
        print(f"MQTT: Sent T={temperature:.1f}°C, H={humidity:.1f}%")
        return True
    except Exception as e:
        print(f"MQTT send failed: {e}")
        return False


def send_via_rest(temperature, humidity):
    """Send data via REST API"""
    try:
        payload = {
            "temperature": round(temperature, 2),
            "humidity": round(humidity, 2),
            "sensor_id": SENSOR_ID
        }
        
        response = requests.post(REST_API_URL, json=payload, timeout=5)
        
        if response.status_code == 201:
            print(f"REST: Sent T={temperature:.1f}°C, H={humidity:.1f}%")
            return True
        else:
            print(f"REST API error: {response.status_code}")
            return False
    except Exception as e:
        print(f"REST send failed: {e}")
        return False


def main():
    """Main loop"""
    print("DHT11 Warehouse Sensor Starting...")
    print(f"Sensor ID: {SENSOR_ID}")
    print(f"GPIO Pin: {DHT_PIN}")
    print(f"Read Interval: {READ_INTERVAL}s")
    print("-" * 50)
    
    # Setup MQTT
    mqtt_connected = setup_mqtt()
    
    print("Starting sensor readings...\n")
    
    try:
        while True:
            # Read sensor
            temperature, humidity = read_sensor()
            
            if temperature is not None and humidity is not None:
                # Send via MQTT
                if mqtt_connected:
                    send_via_mqtt(temperature, humidity)
                
                # Optionally send via REST as backup
                # send_via_rest(temperature, humidity)
                
                print(f"Temperature: {temperature:.1f}°C | Humidity: {humidity:.1f}%")
            else:
                print("Sensor read failed, skipping...")
            
            print("-" * 50)
            time.sleep(READ_INTERVAL)
            
    except KeyboardInterrupt:
        print("\nStopping sensor...")
        if mqtt_client:
            mqtt_client.loop_stop()
            mqtt_client.disconnect()
        print("Sensor stopped")


if __name__ == "__main__":
    main()
