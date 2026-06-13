# 🍽️ RestaurantOS

> A full-stack restaurant management system built with Flask, MySQL, and Docker — covering menu, orders, inventory, and billing in one clean interface.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0.3-000000?style=flat-square&logo=flask&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?style=flat-square&logo=mysql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)
![Jenkins](https://img.shields.io/badge/CI-Jenkins-D24939?style=flat-square&logo=jenkins&logoColor=white)
![pytest](https://img.shields.io/badge/Tests-pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)

---

## 📋 Features

- **Dashboard** — today's revenue, order count, most popular item, 7-day revenue bar chart, low-stock alerts
- **Menu Management** — add/edit/delete items grouped by category, toggle availability
- **Order Management** — Kanban board (pending → preparing → ready → paid), create orders from menu
- **Inventory** — stock levels with low-stock highlighting, auto-deduction when orders are paid
- **Billing** — view paid orders, generate PDF receipts with itemized list + 14% VAT

---

## 🏗️ Architecture

```
Browser (Jinja2 + Chart.js + Fetch API)
        │
        ▼
Flask App (Blueprints: dashboard, menu, orders, inventory, billing)
        │
        ▼
SQLAlchemy ORM
        │
        ▼
MySQL 8.0 (Docker container)

CI/CD: Jenkins → Build → Test (pytest) → Deploy (docker-compose)
```

---

## 🚀 Installation

```bash
git clone https://github.com/yourusername/restaurant-management.git
cd restaurant-management
cp .env.example .env        # edit credentials if needed
docker-compose up --build
```

Open **http://localhost:5000** in your browser. Sample data is seeded automatically.

---

## 🗄️ Database Schema

| Table | Key Columns |
|---|---|
| `categories` | id, name |
| `menu_items` | id, name, category_id, price, description, is_available |
| `inventory` | id, item_name, quantity, unit, reorder_threshold |
| `orders` | id, table_number, status, created_at, total_amount |
| `order_items` | id, order_id, menu_item_id, quantity, unit_price |
| `inventory_usage` | id, order_id, inventory_id, quantity_used |

---

## 🧪 Tests

```bash
TESTING=true python -m pytest tests/ -v
```

7 tests covering: DB seeding, menu item creation, order creation, API endpoints, status flow validation.

---

## 🔧 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11, Flask 3.0, SQLAlchemy |
| Database | MySQL 8.0 |
| Frontend | Jinja2, Chart.js, Vanilla JS |
| PDF | ReportLab |
| Container | Docker, Docker Compose |
| CI/CD | Jenkins |

---

*AS4G Portfolio Project 1 — Abdullah Shoukry*
