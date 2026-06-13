from flask import Blueprint, render_template, request, jsonify
from ..models import db, Order, OrderItem, MenuItem, Inventory, InventoryUsage, RECIPE_MAP

orders_bp = Blueprint('orders', __name__)

STATUS_FLOW = ['pending', 'preparing', 'ready', 'paid']


@orders_bp.route('/')
def index():
    return render_template('orders.html')


@orders_bp.route('/api/orders')
def get_orders():
    status = request.args.get('status')
    query = Order.query
    if status:
        query = query.filter(Order.status == status)
    else:
        query = query.filter(Order.status != 'paid')
    orders = query.order_by(Order.created_at.desc()).all()
    return jsonify([o.to_dict() for o in orders])


@orders_bp.route('/api/orders', methods=['POST'])
def create_order():
    data = request.get_json()
    if not data or not data.get('table_number'):
        return jsonify({'error': 'Table number required'}), 400

    order = Order(table_number=data['table_number'], status='pending', total_amount=0)
    db.session.add(order)
    db.session.flush()

    total = 0
    for item_data in data.get('items', []):
        menu_item = MenuItem.query.get(item_data['menu_item_id'])
        if not menu_item:
            continue
        qty = int(item_data.get('quantity', 1))
        oi = OrderItem(
            order_id=order.id,
            menu_item_id=menu_item.id,
            quantity=qty,
            unit_price=menu_item.price,
        )
        db.session.add(oi)
        total += menu_item.price * qty

    order.total_amount = round(total, 2)
    db.session.commit()
    return jsonify(order.to_dict()), 201


@orders_bp.route('/api/orders/<int:order_id>/status', methods=['PUT'])
def update_status(order_id):
    order = Order.query.get_or_404(order_id)
    data = request.get_json()
    new_status = data.get('status')

    if new_status not in STATUS_FLOW:
        return jsonify({'error': 'Invalid status'}), 400

    current_idx = STATUS_FLOW.index(order.status)
    new_idx = STATUS_FLOW.index(new_status)
    if new_idx != current_idx + 1:
        return jsonify({'error': f'Cannot move from {order.status} to {new_status}'}), 400

    order.status = new_status

    # Deduct inventory when order is marked paid
    if new_status == 'paid':
        _deduct_inventory(order)

    db.session.commit()
    return jsonify(order.to_dict())


@orders_bp.route('/api/orders/<int:order_id>', methods=['DELETE'])
def delete_order(order_id):
    order = Order.query.get_or_404(order_id)
    db.session.delete(order)
    db.session.commit()
    return jsonify({'message': 'Deleted'})


def _deduct_inventory(order):
    for order_item in order.items:
        menu_item_name = order_item.menu_item.name
        recipe = RECIPE_MAP.get(menu_item_name, [])
        for inv_name, qty_per_unit in recipe:
            inv = Inventory.query.filter_by(item_name=inv_name).first()
            if inv:
                total_used = qty_per_unit * order_item.quantity
                inv.quantity = max(0, inv.quantity - total_used)
                usage = InventoryUsage(
                    order_id=order.id,
                    inventory_id=inv.id,
                    quantity_used=total_used
                )
                db.session.add(usage)
