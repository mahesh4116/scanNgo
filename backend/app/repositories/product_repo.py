from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.product import Product
import uuid


class ProductRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_barcode(self, barcode: str, store_id: uuid.UUID) -> Product | None:
        """Uses idx_products_barcode — extremely fast lookup."""
        result = await self.db.execute(
            select(Product).where(
                Product.barcode == barcode,
                Product.store_id == store_id,
                Product.is_active == True,
            )
        )
        return result.scalar_one_or_none()

    async def get_by_id(self, product_id: uuid.UUID) -> Product | None:
        result = await self.db.execute(select(Product).where(Product.id == product_id))
        return result.scalar_one_or_none()

    async def list_by_store(self, store_id: uuid.UUID, category: str | None = None) -> list[Product]:
        query = select(Product).where(Product.store_id == store_id, Product.is_active == True)
        if category:
            query = query.where(Product.category == category)
        result = await self.db.execute(query.order_by(Product.product_name))
        return result.scalars().all()

    async def decrement_stock(self, product_id: uuid.UUID, qty: int) -> None:
        from sqlalchemy import update
        await self.db.execute(
            update(Product)
            .where(Product.id == product_id)
            .values(stock_quantity=Product.stock_quantity - qty)
        )
