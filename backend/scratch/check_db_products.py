import asyncio
from app.db.session import AsyncSessionLocal
from sqlalchemy import select
from app.models.store import Store
from app.models.product import Product
from app.models.user import User
from app.models.cart import CartItem
from app.models.order import Order, OrderItem
from app.models.ai_fraud_loyalty import AiChatHistory, FraudEvent, LoyaltyTransaction
from app.models.qr_token import QRToken

async def main():
    async with AsyncSessionLocal() as db:
        res = await db.execute(select(Product))
        products = res.scalars().all()
        print(f"Total products in DB: {len(products)}")
        for p in products:
            if not p.product_name or ',' in p.product_name or len(p.product_name.strip()) <= 1:
                print(f"🚨 SUSPICIOUS: ID={p.id}, Barcode={p.barcode}, Name='{p.product_name}', StoreID={p.store_id}")
            else:
                pass # print(f"Product: {p.product_name} (Store: {p.store_id})")

if __name__ == '__main__':
    asyncio.run(main())
