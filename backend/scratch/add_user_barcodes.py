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
        # Check if we have the products in database
        res = await db.execute(select(Product))
        products = res.scalars().all()
        print(f"Total products in DB: {len(products)}")
        
        # We want to add/update products for the user's barcodes:
        # 8901262000012 -> Amul Taaza Milk
        # 8901063012345 -> Bread
        
        # Let's see if we can find existing store_ids
        res_stores = await db.execute(select(Product.store_id).distinct())
        store_ids = res_stores.scalars().all()
        print(f"Store IDs: {store_ids}")
        
        for store_id in store_ids:
            # Let's check if there is Amul Taaza Milk 1L for this store
            res_milk = await db.execute(
                select(Product).where(Product.store_id == store_id, Product.barcode == "8901262000012")
            )
            milk_exists = res_milk.scalar_one_or_none()
            if not milk_exists:
                # Find the seeded one to copy details
                res_seed_milk = await db.execute(
                    select(Product).where(Product.store_id == store_id, Product.barcode == "8901234567890")
                )
                seed_milk = res_seed_milk.scalar_one_or_none()
                if seed_milk:
                    # Let's clone or insert the new barcode
                    import uuid
                    new_milk = Product(
                        id=uuid.uuid4(),
                        barcode="8901262000012",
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
                    db.add(new_milk)
                    print(f"Added user milk barcode 8901262000012 for store {store_id}")
            
            # Let's check if there is Bread for this store
            res_bread = await db.execute(
                select(Product).where(Product.store_id == store_id, Product.barcode == "8901063012345")
            )
            bread_exists = res_bread.scalar_one_or_none()
            if not bread_exists:
                # Find the seeded one (Britannia Brown Bread 400g)
                res_seed_bread = await db.execute(
                    select(Product).where(Product.store_id == store_id, Product.barcode == "8901234567912")
                )
                seed_bread = res_seed_bread.scalar_one_or_none()
                if seed_bread:
                    import uuid
                    new_bread = Product(
                        id=uuid.uuid4(),
                        barcode="8901063012345",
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
                    db.add(new_bread)
                    print(f"Added user bread barcode 8901063012345 for store {store_id}")
        
        await db.commit()
        print("Done!")

if __name__ == '__main__':
    asyncio.run(main())
