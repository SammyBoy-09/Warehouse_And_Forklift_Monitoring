from app import create_app, socketio
from app.config import Config

app = create_app()

if __name__ == '__main__':
    print(f"Starting Warehouse IoT Server on {Config.HOST}:{Config.PORT}")
    print(f"MQTT Broker: {Config.MQTT_BROKER}:{Config.MQTT_PORT}")
    print(f"Database: SQLite ({Config.DATABASE})")
    print("\nServer ready! Dashboard will receive real-time updates via WebSocket.")
    
    socketio.run(
        app,
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG,
        allow_unsafe_werkzeug=True
    )
