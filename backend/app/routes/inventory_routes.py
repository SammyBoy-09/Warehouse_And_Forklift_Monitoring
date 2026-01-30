from flask import Blueprint, jsonify, request
from datetime import datetime

from app.models import Inventory, InventoryTransaction

inventory_bp = Blueprint('inventory', __name__)


@inventory_bp.route('/', methods=['GET'])
def get_all_inventory():
    """Get all inventory items"""
    try:
        status = request.args.get('status')
        zone = request.args.get('zone')
        
        query = Inventory.select()
        if status:
            query = query.where(Inventory.status == status)
        if zone:
            query = query.where(Inventory.zone == zone)
        
        items = list(query)
        
        return jsonify({
            'count': len(items),
            'items': [item.to_dict() for item in items]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@inventory_bp.route('/<item_id>', methods=['GET'])
def get_inventory_item(item_id):
    """Get specific inventory item"""
    try:
        item = Inventory.get_or_none(Inventory.item_id == item_id)
        if item:
            return jsonify(item.to_dict()), 200
        return jsonify({'message': 'Item not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@inventory_bp.route('/', methods=['POST'])
def create_inventory_item():
    """Create new inventory item"""
    try:
        data = request.get_json()
        import json
        
        pos = data.get('position', {})
        item = Inventory.create(
            item_id=data['item_id'],
            item_name=data['item_name'],
            category=data.get('category'),
            quantity=data.get('quantity', 0),
            unit=data.get('unit', 'boxes'),
            zone=data.get('zone'),
            shelf=data.get('shelf'),
            position=json.dumps(pos) if pos else None,
            description=data.get('description'),
            status=data.get('status', 'in_stock')
        )
        
        return jsonify(item.to_dict()), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@inventory_bp.route('/<item_id>', methods=['PUT'])
def update_inventory_item(item_id):
    """Update inventory item"""
    try:
        item = Inventory.get_or_none(Inventory.item_id == item_id)
        if not item:
            return jsonify({'message': 'Item not found'}), 404
        
        data = request.get_json()
        import json
        
        for key, value in data.items():
            if hasattr(item, key):
                if key == 'position' and value:
                    setattr(item, key, json.dumps(value))
                else:
                    setattr(item, key, value)
        
        item.last_updated = datetime.utcnow()
        item.save()
        
        return jsonify(item.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@inventory_bp.route('/<item_id>', methods=['DELETE'])
def delete_inventory_item(item_id):
    """Delete inventory item"""
    try:
        item = Inventory.get_or_none(Inventory.item_id == item_id)
        if not item:
            return jsonify({'message': 'Item not found'}), 404
        
        item.delete_instance()
        return jsonify({'message': 'Item deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@inventory_bp.route('/transactions', methods=['GET'])
def get_transactions():
    """Get inventory transactions"""
    try:
        forklift_id = request.args.get('forklift_id')
        transaction_type = request.args.get('type')
        limit = int(request.args.get('limit', 100))
        
        query = InventoryTransaction.select()
        if forklift_id:
            query = query.where(InventoryTransaction.forklift_id == forklift_id)
        if transaction_type:
            query = query.where(InventoryTransaction.transaction_type == transaction_type)
        
        transactions = list(query.order_by(InventoryTransaction.timestamp.desc()).limit(limit))
        
        return jsonify({
            'count': len(transactions),
            'transactions': [t.to_dict() for t in transactions]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@inventory_bp.route('/transactions', methods=['POST'])
def create_transaction():
    """Create inventory transaction"""
    try:
        data = request.get_json()
        import json
        
        item = Inventory.get_or_none(Inventory.item_id == data['item_id'])
        if not item:
            return jsonify({'message': 'Item not found'}), 404
        
        from_loc = data.get('from_location', {})
        to_loc = data.get('to_location', {})
        
        transaction = InventoryTransaction.create(
            transaction_id=data['transaction_id'],
            item=item,
            forklift_id=data.get('forklift_id'),
            transaction_type=data['transaction_type'],
            quantity=data['quantity'],
            from_location=json.dumps(from_loc) if from_loc else None,
            to_location=json.dumps(to_loc) if to_loc else None,
            image_url=data.get('image_url'),
            detected_count=data.get('detected_count'),
            notes=data.get('notes')
        )
        
        # Update inventory quantity based on transaction type
        if data['transaction_type'] == 'pickup':
            item.quantity -= data['quantity']
        elif data['transaction_type'] == 'dropoff':
            item.quantity += data['quantity']
        elif data['transaction_type'] == 'dispatch':
            item.quantity -= data['quantity']
            item.status = 'dispatched'
        
        item.last_updated = datetime.utcnow()
        item.save()
        
        return jsonify(transaction.to_dict()), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400
