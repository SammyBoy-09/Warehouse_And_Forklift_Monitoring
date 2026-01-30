from peewee import (
    Model, CharField, IntegerField, FloatField,
    DateTimeField, TextField, ForeignKeyField
)
from datetime import datetime
import json
from app.models.database import db


class Inventory(Model):
    """Model for warehouse inventory items"""
    
    item_id = CharField(unique=True, index=True)
    item_name = CharField()
    category = CharField(null=True)
    quantity = IntegerField(default=0)
    unit = CharField(default='boxes')
    
    # Location information
    zone = CharField(null=True, index=True)
    shelf = CharField(null=True)
    position = TextField(null=True)  # JSON string
    
    # Metadata
    last_updated = DateTimeField(default=datetime.utcnow)
    image_url = CharField(null=True)
    description = TextField(null=True)
    
    # Status
    status = CharField(default='in_stock', index=True)  # in_stock, out_of_stock, in_transit, dispatched
    
    class Meta:
        database = db
        table_name = 'inventory'
    
    def to_dict(self):
        pos = None
        if self.position:
            try:
                pos = json.loads(self.position)
            except:
                pos = {}
        
        return {
            'id': self.id,
            'item_id': self.item_id,
            'item_name': self.item_name,
            'category': self.category,
            'quantity': self.quantity,
            'unit': self.unit,
            'zone': self.zone,
            'shelf': self.shelf,
            'position': pos,
            'last_updated': self.last_updated.isoformat(),
            'image_url': self.image_url,
            'description': self.description,
            'status': self.status
        }


class InventoryTransaction(Model):
    """Model for inventory movement transactions"""
    
    transaction_id = CharField(unique=True, index=True)
    item = ForeignKeyField(Inventory, backref='transactions')
    forklift_id = CharField(null=True, index=True)
    
    transaction_type = CharField(index=True)  # pickup, dropoff, relocation, dispatch
    quantity = IntegerField()
    
    # Location information
    from_location = TextField(null=True)  # JSON string
    to_location = TextField(null=True)  # JSON string
    
    # Image evidence
    image_url = CharField(null=True)
    detected_count = IntegerField(null=True)
    
    timestamp = DateTimeField(default=datetime.utcnow, index=True)
    notes = TextField(null=True)
    
    class Meta:
        database = db
        table_name = 'inventory_transactions'
    
    def to_dict(self):
        from_loc = None
        to_loc = None
        
        if self.from_location:
            try:
                from_loc = json.loads(self.from_location)
            except:
                from_loc = {}
        
        if self.to_location:
            try:
                to_loc = json.loads(self.to_location)
            except:
                to_loc = {}
        
        return {
            'id': self.id,
            'transaction_id': self.transaction_id,
            'item_id': self.item.item_id if self.item else None,
            'item_name': self.item.item_name if self.item else None,
            'forklift_id': self.forklift_id,
            'transaction_type': self.transaction_type,
            'quantity': self.quantity,
            'from_location': from_loc,
            'to_location': to_loc,
            'image_url': self.image_url,
            'detected_count': self.detected_count,
            'timestamp': self.timestamp.isoformat(),
            'notes': self.notes
        }
