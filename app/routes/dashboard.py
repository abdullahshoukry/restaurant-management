from flask import Blueprint, render_template, jsonify
from ..models import db, Order, MenuItem, OrderItem, Inventory
from datetime import datetime, timedelta
from sqlalchemy import func

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
def index():
    return render_template('dashboard.html')


@dashboard_bp.route('/api/dashboard/stats')
def dashboard_stats():
    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())

    # Today's revenue
    revenue_result = db.session.query(func.sum(Order.total_amount)).filter(
        Order.status == 'paid',
        Order.created_at >= today_start
    ).scalar()
    today_revenue = round(revenue_result or 0, 2)

    # Today's order count
    order_count = Order.query.filter(Order.created_at >= today_start).count()

    # Most popular item today
    popular = db.session.query(
        MenuItem.name,
        func.sum(OrderItem.quantity).label('total_qty')
    ).join(OrderItem, MenuItem.id == OrderItem.menu_item_id)\
     .join(Order, Order.id == OrderItem.order_id)\
     .filter(Order.created_at >= today_start)\
     .group_by(MenuItem.id, MenuItem.name)\
     .order_by(func.sum(OrderItem.quantity).desc())\
     .first()

    popular_item = popular.name if popular else 'N/A'

    # Revenue last 7 days
    revenue_chart = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_start = datetime.combine(day, datetime.min.time())
        day_end = datetime.combine(day, datetime.max.time())
        rev = db.session.query(func.sum(Order.total_amount)).filter(
            Order.status == 'paid',
            Order.created_at >= day_start,
            Order.created_at <= day_end
        ).scalar()
        revenue_chart.append({
            'date': day.strftime('%b %d'),
            'revenue': round(rev or 0, 2)
        })

    # Low stock alerts
    low_stock = Inventory.query.filter(Inventory.quantity <= Inventory.reorder_threshold).all()
    low_stock_list = [i.to_dict() for i in low_stock]

    return jsonify({
        'today_revenue': today_revenue,
        'order_count': order_count,
        'popular_item': popular_item,
        'revenue_chart': revenue_chart,
        'low_stock': low_stock_list,
    })
