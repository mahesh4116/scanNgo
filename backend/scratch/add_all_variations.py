import asyncio
from app.db.session import AsyncSessionLocal
from sqlalchemy import select

# Import all models to register them with SQLAlchemy mapper
from app.models.store import Store
from app.models.product import Product
from app.models.user import User
from app.models.cart import CartItem
from app.models.order import Order, OrderItem
from app.models.ai_fraud_loyalty import AiChatHistory, FraudEvent, LoyaltyTransaction
from app.models.qr_token import QRToken

async def main():
    async with AsyncSessionLocal() as db:
        res_stores = await db.execute(select(Product.store_id).distinct())
        store_ids = res_stores.scalars().all()
        
        # We want to ensure all these barcodes exist for each store:
        # User exact: "8901262000012", "8901063012345"
        # User EAN-13 corrected: "8901262000017", "8901063012349"
        
        milk_barcodes = ["8901262000012", "8901262000017"]
        bread_barcodes = ["8901063012345", "8901063012349"]
        
        for store_id in store_ids:
            # Add milk variations
            for barcode in milk_barcodes:
                res = await db.execute(
                    select(Product).where(Product.store_id == store_id, Product.barcode == barcode)
                )
                if not res.scalar_one_or_none():
                    res_seed = await db.execute(
                        select(Product).where(Product.store_id == store_id, Product.barcode == "8901234567890")
                    )
                    seed_milk = res_seed.scalar_one_or_none()
                    if seed_milk:
                        import uuid
                        new_product = Product(
                            id=uuid.uuid4(),
                            barcode=barcode,
                            product_name="Amul Taaza Milk",
                            category=seed_milk.category,
                            brand=seed_milk.brand,
                            description=seed_milk.description,
                            price=seed_milk.price,
                            mrp=seed_milk.mrp,
                            stock_quantity=seed_milk.stock_quantity,
                            gst_percentage=seed_milk.gst_percentage,
                            store_id=store_id,
                            is_active=True,
                            product_image=seed_milk.product_image
                        )
                        db.add(new_product)
                        print(f"Added milk barcode {barcode} for store {store_id}")
            
            # Add bread variations
            for barcode in bread_barcodes:
                res = await db.execute(
                    select(Product).where(Product.store_id == store_id, Product.barcode == barcode)
                )
                if not res.scalar_one_or_none():
                    res_seed = await db.execute(
                        select(Product).where(Product.store_id == store_id, Product.barcode == "8901234567912")
                    )
                    seed_bread = res_seed.scalar_one_or_none()
                    if seed_bread:
                        import uuid
                        new_product = Product(
                            id=uuid.uuid4(),
                            barcode=barcode,
                            product_name="Bread",
                            category=seed_bread.category,
                            brand=seed_bread.brand,
                            description=seed_bread.description,
                            price=seed_bread.price,
                            mrp=seed_bread.mrp,
                            stock_quantity=seed_bread.stock_quantity,
                            gst_percentage=seed_bread.gst_percentage,
                            store_id=store_id,
                            is_active=True,
                            product_image=seed_bread.product_image
                        )
                        db.add(new_product)
                        print(f"Added bread barcode {barcode} for store {store_id}")
                        
        await db.commit()
        print("Database variations synchronized successfully!")

if __name__ == '__main__':
    asyncio.run(main())
