import os
import time
from flask import Flask
from .models import db


def create_app():
    app = Flask(__name__)

    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')

    testing = os.environ.get('TESTING', 'false').lower() == 'true'

    if testing:
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        app.config['TESTING'] = True
    else:
        mysql_host = os.environ.get('MYSQL_HOST', 'localhost')
        mysql_port = os.environ.get('MYSQL_PORT', '3306')
        mysql_user = os.environ.get('MYSQL_USER', 'restaurant_user')
        mysql_password = os.environ.get('MYSQL_PASSWORD', 'restaurant_pass')
        mysql_db = os.environ.get('MYSQL_DB', 'restaurant_db')
        app.config['SQLALCHEMY_DATABASE_URI'] = (
            f'mysql+pymysql://{mysql_user}:{mysql_password}@{mysql_host}:{mysql_port}/{mysql_db}'
        )

    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    # Register blueprints
    from .routes.dashboard import dashboard_bp
    from .routes.menu import menu_bp
    from .routes.orders import orders_bp
    from .routes.inventory import inventory_bp
    from .routes.billing import billing_bp

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(menu_bp, url_prefix='/menu')
    app.register_blueprint(orders_bp, url_prefix='/orders')
    app.register_blueprint(inventory_bp, url_prefix='/inventory')
    app.register_blueprint(billing_bp, url_prefix='/billing')

    # Create tables and seed data
    with app.app_context():
        if testing:
            db.create_all()
            _seed_data()
        else:
            # Retry DB connection on startup
            for attempt in range(10):
                try:
                    db.create_all()
                    _seed_data()
                    break
                except Exception as e:
                    if attempt < 9:
                        print(f"DB not ready, retrying in 3s... ({e})")
                        time.sleep(3)
                    else:
                        raise

    return app


def _seed_data():
    from .models import Category, MenuItem, Inventory
    if Category.query.count() == 0:
        categories = [
            Category(name='Starters'),
            Category(name='Main Course'),
            Category(name='Desserts'),
            Category(name='Beverages'),
        ]
        db.session.add_all(categories)
        db.session.flush()

        items = [
            MenuItem(name='Garlic Bread', category_id=categories[0].id, price=4.50, description='Toasted bread with garlic butter', is_available=True),
            MenuItem(name='Soup of the Day', category_id=categories[0].id, price=6.00, description='Ask your waiter for today\'s special', is_available=True),
            MenuItem(name='Caesar Salad', category_id=categories[0].id, price=8.50, description='Romaine, croutons, parmesan, Caesar dressing', is_available=True),
            MenuItem(name='Grilled Chicken', category_id=categories[1].id, price=16.00, description='Herb-marinated chicken breast with seasonal vegetables', is_available=True),
            MenuItem(name='Beef Burger', category_id=categories[1].id, price=14.50, description='200g beef patty, cheddar, lettuce, tomato, fries', is_available=True),
            MenuItem(name='Pasta Carbonara', category_id=categories[1].id, price=13.00, description='Spaghetti, pancetta, egg, parmesan', is_available=True),
            MenuItem(name='Margherita Pizza', category_id=categories[1].id, price=12.00, description='Tomato sauce, mozzarella, fresh basil', is_available=True),
            MenuItem(name='Chocolate Lava Cake', category_id=categories[2].id, price=7.00, description='Warm chocolate cake with vanilla ice cream', is_available=True),
            MenuItem(name='Tiramisu', category_id=categories[2].id, price=6.50, description='Classic Italian dessert', is_available=True),
            MenuItem(name='Coca-Cola', category_id=categories[3].id, price=2.50, description='330ml can', is_available=True),
            MenuItem(name='Fresh Orange Juice', category_id=categories[3].id, price=3.50, description='Freshly squeezed', is_available=True),
            MenuItem(name='Coffee', category_id=categories[3].id, price=2.00, description='Espresso, Americano, Latte, Cappuccino', is_available=True),
        ]
        db.session.add_all(items)

    if Inventory.query.count() == 0:
        inventory = [
            Inventory(item_name='Chicken Breast', quantity=15.0, unit='kg', reorder_threshold=5.0),
            Inventory(item_name='Beef Mince', quantity=10.0, unit='kg', reorder_threshold=4.0),
            Inventory(item_name='Pasta', quantity=8.0, unit='kg', reorder_threshold=2.0),
            Inventory(item_name='Tomatoes', quantity=20.0, unit='kg', reorder_threshold=5.0),
            Inventory(item_name='Mozzarella', quantity=6.0, unit='kg', reorder_threshold=2.0),
            Inventory(item_name='Eggs', quantity=60.0, unit='units', reorder_threshold=20.0),
            Inventory(item_name='Flour', quantity=25.0, unit='kg', reorder_threshold=5.0),
            Inventory(item_name='Butter', quantity=3.0, unit='kg', reorder_threshold=1.0),
            Inventory(item_name='Garlic', quantity=2.0, unit='kg', reorder_threshold=0.5),
            Inventory(item_name='Coca-Cola Cans', quantity=48.0, unit='units', reorder_threshold=12.0),
            Inventory(item_name='Coffee Beans', quantity=2.5, unit='kg', reorder_threshold=0.5),
            Inventory(item_name='Chocolate', quantity=4.0, unit='kg', reorder_threshold=1.0),
        ]
        db.session.add_all(inventory)

    db.session.commit()
