from flask import Blueprint, render_template, request, jsonify
from ..models import db, MenuItem, Category

menu_bp = Blueprint('menu', __name__)


@menu_bp.route('/')
def index():
    return render_template('menu.html')


@menu_bp.route('/api/categories')
def get_categories():
    categories = Category.query.all()
    return jsonify([c.to_dict() for c in categories])


@menu_bp.route('/api/items')
def get_items():
    items = MenuItem.query.all()
    return jsonify([i.to_dict() for i in items])


@menu_bp.route('/api/items', methods=['POST'])
def create_item():
    data = request.get_json()
    if not data or not data.get('name') or not data.get('category_id') or not data.get('price'):
        return jsonify({'error': 'Missing required fields'}), 400
    item = MenuItem(
        name=data['name'],
        category_id=data['category_id'],
        price=float(data['price']),
        description=data.get('description', ''),
        is_available=data.get('is_available', True),
    )
    db.session.add(item)
    db.session.commit()
    return jsonify(item.to_dict()), 201


@menu_bp.route('/api/items/<int:item_id>', methods=['PUT'])
def update_item(item_id):
    item = MenuItem.query.get_or_404(item_id)
    data = request.get_json()
    if 'name' in data:
        item.name = data['name']
    if 'category_id' in data:
        item.category_id = data['category_id']
    if 'price' in data:
        item.price = float(data['price'])
    if 'description' in data:
        item.description = data['description']
    if 'is_available' in data:
        item.is_available = data['is_available']
    db.session.commit()
    return jsonify(item.to_dict())


@menu_bp.route('/api/items/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    item = MenuItem.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    return jsonify({'message': 'Deleted'})


@menu_bp.route('/api/items/<int:item_id>/toggle', methods=['POST'])
def toggle_availability(item_id):
    item = MenuItem.query.get_or_404(item_id)
    item.is_available = not item.is_available
    db.session.commit()
    return jsonify(item.to_dict())
