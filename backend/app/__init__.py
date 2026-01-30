from flask import Flask
from flask_cors import CORS
from flask_socketio import SocketIO
import os

from app.config import Config

socketio = SocketIO()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Enable CORS
    CORS(app, resources={r"/*": {"origins": "*"}})
    
    # Initialize SocketIO (use threading for Python 3.13+ compatibility)
    socketio.init_app(app, cors_allowed_origins="*", async_mode='threading')
    
    # Initialize SQLite Database
    from app.models import init_db
    init_db(app.config['DATABASE'])
    
    # Create upload folder
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Register blueprints
    from app.routes.sensor_routes import sensor_bp
    from app.routes.forklift_routes import forklift_bp
    from app.routes.inventory_routes import inventory_bp
    from app.routes.analytics_routes import analytics_bp
    
    app.register_blueprint(sensor_bp, url_prefix='/api/sensors')
    app.register_blueprint(forklift_bp, url_prefix='/api/forklift')
    app.register_blueprint(inventory_bp, url_prefix='/api/inventory')
    app.register_blueprint(analytics_bp, url_prefix='/api/analytics')
    
    # Initialize MQTT service
    from app.services.mqtt_service import mqtt_service
    mqtt_service.init_app(app, socketio)
    
    @app.route('/')
    def index():
        return {'message': 'Warehouse IoT Monitoring System API', 'status': 'running'}
    
    @app.route('/health')
    def health():
        return {'status': 'healthy'}
    
    return app
