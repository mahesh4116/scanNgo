"""
Repository package — exports all repository classes for easy import.

Usage:
    from app.repositories import UserRepository, CartRepository, OrderRepository
"""

from app.repositories.user_repo import UserRepository
from app.repositories.store_repo import StoreRepository
from app.repositories.product_repo import ProductRepository
from app.repositories.cart_repo import CartRepository
from app.repositories.order_repo import OrderRepository
from app.repositories.loyalty_repo import LoyaltyRepository, FraudRepository
from app.repositories.qr_repo import QRRepository
from app.repositories.ai_repo import AiChatRepository

__all__ = [
    "UserRepository",
    "StoreRepository",
    "ProductRepository",
    "CartRepository",
    "OrderRepository",
    "LoyaltyRepository",
    "FraudRepository",
    "QRRepository",
    "AiChatRepository",
]
