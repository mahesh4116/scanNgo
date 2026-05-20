"""
API v1 router package.
All sub-routers are imported here and re-exported for use in main.py.
"""
from app.api.v1 import auth, users, stores, products, cart, orders, ai, loyalty, admin, fraud

__all__ = ["auth", "users", "stores", "products", "cart", "orders", "ai", "loyalty", "admin", "fraud"]
