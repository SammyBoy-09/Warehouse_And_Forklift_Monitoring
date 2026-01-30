from peewee import SqliteDatabase
import os

# Global database instance
db = SqliteDatabase(None)

def init_db(database_path):
    """Initialize SQLite database"""
    db.init(database_path)
    
    # Import all models
    from app.models.sensor_data import WarehouseSensor
    from app.models.forklift import Forklift, ForkliftLocation, VibrationData
    from app.models.inventory import Inventory, InventoryTransaction
    
    # Create tables if they don't exist
    db.create_tables([
        WarehouseSensor,
        Forklift,
        ForkliftLocation,
        VibrationData,
        Inventory,
        InventoryTransaction
    ], safe=True)
    
    print(f"✓ SQLite database initialized: {database_path}")
