import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-me')
    DEBUG = os.getenv('FLASK_DEBUG', 'True') == 'True'
    
    # Server
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    
    # SQLite Database
    DATABASE = os.getenv('DATABASE', 'warehouse_iot.db')
    
    # MQTT
    MQTT_BROKER = os.getenv('MQTT_BROKER', 'localhost')
    MQTT_PORT = int(os.getenv('MQTT_PORT', 1883))
    MQTT_USERNAME = os.getenv('MQTT_USERNAME', '')
    MQTT_PASSWORD = os.getenv('MQTT_PASSWORD', '')
    MQTT_KEEPALIVE = int(os.getenv('MQTT_KEEPALIVE', 60))
    
    # MQTT Topics
    MQTT_TOPICS = {
        'forklift': os.getenv('MQTT_TOPIC_FORKLIFT', 'warehouse/forklift/+/data'),
        'warehouse': os.getenv('MQTT_TOPIC_WAREHOUSE', 'warehouse/environment/data'),
        'camera': os.getenv('MQTT_TOPIC_CAMERA', 'warehouse/forklift/+/image'),
        'gps': os.getenv('MQTT_TOPIC_GPS', 'warehouse/forklift/+/gps'),
        'vibration': os.getenv('MQTT_TOPIC_VIBRATION', 'warehouse/forklift/+/vibration')
    }
    
    # Image Processing
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads/images')
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))
    YOLO_MODEL = os.getenv('YOLO_MODEL', 'yolov8n.pt')
    
    # Alert Thresholds
    TEMP_MIN = float(os.getenv('TEMP_MIN', 15))
    TEMP_MAX = float(os.getenv('TEMP_MAX', 30))
    HUMIDITY_MIN = float(os.getenv('HUMIDITY_MIN', 30))
    HUMIDITY_MAX = float(os.getenv('HUMIDITY_MAX', 70))
    VIBRATION_THRESHOLD = float(os.getenv('VIBRATION_THRESHOLD', 5.0))
    
    # Data Retention
    SENSOR_DATA_RETENTION = int(os.getenv('SENSOR_DATA_RETENTION', 7))
    GPS_DATA_RETENTION = int(os.getenv('GPS_DATA_RETENTION', 30))
