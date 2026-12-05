import json
import os
from models import Product, User, Coupon, Order

DATA_FILE = "store_data.json"


def seed_default_data():
    """Creates initial catalog, coupons, and an admin account on first launch."""
    products = {
        "P101": Product("P101", "Wireless Noise-Canceling Headphones", "Electronics", 2999.0, 15),
        "P102": Product("P102", "Mechanical Gaming Keyboard", "Electronics", 3499.0, 10),
        "P103": Product("P103", "Cotton Oversized Hoodie", "Clothing", 1299.0, 25),
        "P104": Product("P104", "Slim Fit Denim Jeans", "Clothing", 1799.0, 20),
        "P105": Product("P105", "Python Crash Course (3rd Ed)", "Books", 850.0, 30),
        "P106": Product("P106", "Clean Code by Robert C. Martin", "Books", 950.0, 18),
        "P107": Product("P107", "Organic Arabica Coffee Beans (500g)", "Groceries", 550.0, 40),
        "P108": Product("P108", "Cold-Pressed Extra Virgin Olive Oil (1L)", "Groceries", 799.0, 22),
    }

    coupons = {
        "WELCOME10": Coupon("WELCOME10", 10, "2027-12-31", 100, 500.0),
        "REFERRAL20": Coupon("REFERRAL20", 20, "2027-12-31", 50, 1000.0),
        "LUCKY15": Coupon("LUCKY15", 15, "2027-12-31", 50, 750.0),
        "EXPIRED50": Coupon("EXPIRED50", 50, "2024-01-01", 10, 100.0),  # For testing expiry validation
    }

    users = {
        "admin": User("admin", "admin123", "ADMINREF", is_admin=True),
        "student": User("student", "pass123", "REFSTUDENT", is_admin=False, earned_coupons=["WELCOME10"]),
    }

    orders = []
    save_data(products, users, coupons, orders)
    return products, users, coupons, orders


def load_data():
    """Loads store state from JSON file with exception handling."""
    if not os.path.exists(DATA_FILE):
        return seed_default_data()

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            raw = json.load(file)

        products = {pid: Product.from_dict(pdata) for pid, pdata in raw.get("products", {}).items()}
        users = {uname: User.from_dict(udata) for uname, udata in raw.get("users", {}).items()}
        coupons = {code: Coupon.from_dict(cdata) for code, cdata in raw.get("coupons", {}).items()}
        orders = [Order.from_dict(odata) for odata in raw.get("orders", [])]
        return products, users, coupons, orders

    except (json.JSONDecodeError, KeyError, IOError) as e:
        print(f"[Warning] Data file corrupted or unreadable ({e}). Re-initializing store...")
        return seed_default_data()


def save_data(products, users, coupons, orders):
    """Persists store state to JSON file."""
    payload = {
        "products": {pid: p.to_dict() for pid, p in products.items()},
        "users": {uname: u.to_dict() for uname, u in users.items()},
        "coupons": {code: c.to_dict() for code, c in coupons.items()},
        "orders": [o.to_dict() for o in orders],
    }
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(payload, file, indent=4)
    except IOError as e:
        print(f"[Error] Failed to save data: {e}")
