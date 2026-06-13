from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    items = db.relationship('MenuItem', backref='category', lazy=True)

    def to_dict(self):
        return {'id': self.id, 'name': self.name}


class MenuItem(db.Model):
    __tablename__ = 'menu_items'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text)
    is_available = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else '',
            'price': self.price,
            'description': self.description,
            'is_available': self.is_available,
        }


class Inventory(db.Model):
    __tablename__ = 'inventory'
    id = db.Column(db.Integer, primary_key=True)
    item_name = db.Column(db.String(150), nullable=False)
    quantity = db.Column(db.Float, nullable=False, default=0)
    unit = db.Column(db.String(50), nullable=False)
    reorder_threshold = db.Column(db.Float, nullable=False, default=0)

    def to_dict(self):
        return {
            'id': self.id,
            'item_name': self.item_name,
            'quantity': self.quantity,
            'unit': self.unit,
            'reorder_threshold': self.reorder_threshold,
            'is_low': self.quantity <= self.reorder_threshold,
        }


class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)
    table_number = db.Column(db.Integer, nullable=False)
    status = db.Column(db.Enum('pending', 'preparing', 'ready', 'paid'), default='pending', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    total_amount = db.Column(db.Float, default=0.0)
    items = db.relationship('OrderItem', backref='order', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'table_number': self.table_number,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'total_amount': self.total_amount,
            'items': [item.to_dict() for item in self.items],
        }


class OrderItem(db.Model):
    __tablename__ = 'order_items'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    menu_item_id = db.Column(db.Integer, db.ForeignKey('menu_items.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Float, nullable=False)
    menu_item = db.relationship('MenuItem', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'order_id': self.order_id,
            'menu_item_id': self.menu_item_id,
            'menu_item_name': self.menu_item.name if self.menu_item else '',
            'quantity': self.quantity,
            'unit_price': self.unit_price,
            'subtotal': self.quantity * self.unit_price,
        }


class InventoryUsage(db.Model):
    __tablename__ = 'inventory_usage'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    inventory_id = db.Column(db.Integer, db.ForeignKey('inventory.id'), nullable=False)
    quantity_used = db.Column(db.Float, nullable=False)


# Recipe mapping: menu_item_name -> list of (inventory_item_name, quantity_used)
RECIPE_MAP = {
    'Grilled Chicken': [('Chicken Breast', 0.25), ('Garlic', 0.02), ('Butter', 0.02)],
    'Beef Burger': [('Beef Mince', 0.2), ('Flour', 0.1), ('Eggs', 1)],
    'Pasta Carbonara': [('Pasta', 0.15), ('Eggs', 2), ('Butter', 0.02)],
    'Margherita Pizza': [('Flour', 0.2), ('Tomatoes', 0.15), ('Mozzarella', 0.1)],
    'Garlic Bread': [('Flour', 0.1), ('Garlic', 0.03), ('Butter', 0.03)],
    'Chocolate Lava Cake': [('Chocolate', 0.1), ('Butter', 0.05), ('Eggs', 2), ('Flour', 0.05)],
    'Coca-Cola': [('Coca-Cola Cans', 1)],
    'Coffee': [('Coffee Beans', 0.02)],
}
