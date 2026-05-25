import asyncio
from app.db.session import AsyncSessionLocal
from app.models.store import Store
from app.models.product import Product
from app.models.user import User
from app.models.cart import CartItem
from app.models.order import Order, OrderItem
from app.models.ai_fraud_loyalty import AiChatHistory, FraudEvent, LoyaltyTransaction
from app.models.qr_token import QRToken
from sqlalchemy import select

async def main():
    async with AsyncSessionLocal() as db:
        res = await db.execute(
            select(Product.product_name, Product.is_active).where(
                Product.store_id == "66224d1f-94af-4741-b519-da402f9baf9f"
            )
        )
        products = res.all()
        print(f"Total products in store: {len(products)}")
        for p in products:
            print(f"- {p[0]} (Active: {p[1]})")

if __name__ == "__main__":
    asyncio.run(main())
