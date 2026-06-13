import os
os.environ['TESTING'] = 'true'
os.environ['SECRET_KEY'] = 'test-secret'

import pytest
from app import create_app
from app.models import db, Category, MenuItem, Order, OrderItem, Inventory


@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def ctx(app):
    with app.app_context():
        yield


# ── Test 1: DB connection & seeded data ─────────────────────────────────────
def test_db_connection_and_seed(app):
    with app.app_context():
        count = Category.query.count()
        assert count > 0, "Categories should be seeded on first run"


# ── Test 2: Menu item creation ───────────────────────────────────────────────
def test_menu_item_creation(app):
    with app.app_context():
        cat = Category.query.first()
        assert cat is not None
        item = MenuItem(
            name='Test Burger',
            category_id=cat.id,
            price=12.99,
            description='A test burger',
            is_available=True,
        )
        db.session.add(item)
        db.session.commit()

        fetched = MenuItem.query.filter_by(name='Test Burger').first()
        assert fetched is not None
        assert fetched.price == 12.99
        assert fetched.is_available is True

        # Cleanup
        db.session.delete(fetched)
        db.session.commit()


# ── Test 3: Order creation ───────────────────────────────────────────────────
def test_order_creation(app):
    with app.app_context():
        cat = Category.query.first()
        item = MenuItem(name='Test Pizza', category_id=cat.id, price=10.00, is_available=True)
        db.session.add(item)
        db.session.flush()

        order = Order(table_number=7, status='pending', total_amount=0)
        db.session.add(order)
        db.session.flush()

        oi = OrderItem(order_id=order.id, menu_item_id=item.id, quantity=2, unit_price=10.00)
        db.session.add(oi)
        order.total_amount = 20.00
        db.session.commit()

        fetched = Order.query.get(order.id)
        assert fetched is not None
        assert fetched.table_number == 7
        assert fetched.status == 'pending'
        assert fetched.total_amount == 20.00
        assert len(fetched.items) == 1

        # Cleanup
        db.session.delete(fetched)
        db.session.delete(item)
        db.session.commit()


# ── Test 4: API — GET menu items ─────────────────────────────────────────────
def test_api_get_menu_items(client):
    res = client.get('/menu/api/items')
    assert res.status_code == 200
    data = res.get_json()
    assert isinstance(data, list)


# ── Test 5: API — Create order ───────────────────────────────────────────────
def test_api_create_order(client, app):
    with app.app_context():
        item = MenuItem.query.filter_by(is_available=True).first()
        assert item is not None

    payload = {
        'table_number': 3,
        'items': [{'menu_item_id': item.id, 'quantity': 1}],
    }
    res = client.post('/orders/api/orders',
                      json=payload,
                      content_type='application/json')
    assert res.status_code == 201
    data = res.get_json()
    assert data['table_number'] == 3
    assert data['status'] == 'pending'


# ── Test 6: API — Inventory endpoint ─────────────────────────────────────────
def test_api_get_inventory(client):
    res = client.get('/inventory/api/inventory')
    assert res.status_code == 200
    data = res.get_json()
    assert isinstance(data, list)
    assert len(data) > 0


# ── Test 7: Order status flow ────────────────────────────────────────────────
def test_order_status_flow(client, app):
    with app.app_context():
        item = MenuItem.query.filter_by(is_available=True).first()

    # Create
    res = client.post('/orders/api/orders',
                      json={'table_number': 10, 'items': [{'menu_item_id': item.id, 'quantity': 1}]},
                      content_type='application/json')
    order_id = res.get_json()['id']

    # pending → preparing
    res = client.put(f'/orders/api/orders/{order_id}/status',
                     json={'status': 'preparing'}, content_type='application/json')
    assert res.status_code == 200
    assert res.get_json()['status'] == 'preparing'

    # preparing → ready
    res = client.put(f'/orders/api/orders/{order_id}/status',
                     json={'status': 'ready'}, content_type='application/json')
    assert res.status_code == 200

    # ready → paid
    res = client.put(f'/orders/api/orders/{order_id}/status',
                     json={'status': 'paid'}, content_type='application/json')
    assert res.status_code == 200
    assert res.get_json()['status'] == 'paid'

    # Cannot skip status
    res2 = client.post('/orders/api/orders',
                       json={'table_number': 11, 'items': [{'menu_item_id': item.id, 'quantity': 1}]},
                       content_type='application/json')
    order_id2 = res2.get_json()['id']
    bad = client.put(f'/orders/api/orders/{order_id2}/status',
                     json={'status': 'paid'}, content_type='application/json')
    assert bad.status_code == 400
