from flask import Blueprint, render_template, request, jsonify
from ..models import db, Inventory

inventory_bp = Blueprint('inventory', __name__)


@inventory_bp.route('/')
def index():
    return render_template('inventory.html')


@inventory_bp.route('/api/inventory')
def get_inventory():
    items = Inventory.query.order_by(Inventory.item_name).all()
    return jsonify([i.to_dict() for i in items])


@inventory_bp.route('/api/inventory', methods=['POST'])
def create_inventory():
    data = request.get_json()
    if not data or not data.get('item_name'):
        return jsonify({'error': 'item_name required'}), 400
    item = Inventory(
        item_name=data['item_name'],
        quantity=float(data.get('quantity', 0)),
        unit=data.get('unit', 'units'),
        reorder_threshold=float(data.get('reorder_threshold', 0)),
    )
    db.session.add(item)
    db.session.commit()
    return jsonify(item.to_dict()), 201


@inventory_bp.route('/api/inventory/<int:item_id>', methods=['PUT'])
def update_inventory(item_id):
    item = Inventory.query.get_or_404(item_id)
    data = request.get_json()
    if 'quantity' in data:
        item.quantity = float(data['quantity'])
    if 'reorder_threshold' in data:
        item.reorder_threshold = float(data['reorder_threshold'])
    if 'item_name' in data:
        item.item_name = data['item_name']
    if 'unit' in data:
        item.unit = data['unit']
    db.session.commit()
    return jsonify(item.to_dict())


@inventory_bp.route('/api/inventory/<int:item_id>', methods=['DELETE'])
def delete_inventory(item_id):
    item = Inventory.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    return jsonify({'message': 'Deleted'})
