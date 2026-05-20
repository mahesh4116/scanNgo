from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.models.cart import CartItem
from app.models.product import Product
import uuid


class CartRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_cart(self, user_id: uuid.UUID, store_id: uuid.UUID) -> list[CartItem]:
        """Fetch all cart items for user+store with products eagerly."""
        result = await self.db.execute(
            select(CartItem)
            .where(CartItem.user_id == user_id, CartItem.store_id == store_id)
            .order_by(CartItem.created_at.asc())
        )
        items = result.scalars().all()
        for item in items:
            await self.db.refresh(item, ["product"])
        return items

    async def get_item(self, user_id: uuid.UUID, product_id: uuid.UUID, store_id: uuid.UUID) -> CartItem | None:
        result = await self.db.execute(
            select(CartItem).where(
                CartItem.user_id == user_id,
                CartItem.product_id == product_id,
                CartItem.store_id == store_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_item_by_id(self, item_id: uuid.UUID, user_id: uuid.UUID) -> CartItem | None:
        result = await self.db.execute(
            select(CartItem).where(CartItem.id == item_id, CartItem.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def add_or_increment(
        self,
        user_id: uuid.UUID,
        product_id: uuid.UUID,
        store_id: uuid.UUID,
        quantity: int,
        unit_price: float,
    ) -> CartItem:
        existing = await self.get_item(user_id, product_id, store_id)
        if existing:
            existing.quantity += quantity
            existing.total_price = existing.unit_price * existing.quantity
            return existing
        item = CartItem(
            id=uuid.uuid4(),
            user_id=user_id,
            product_id=product_id,
            store_id=store_id,
            quantity=quantity,
            unit_price=unit_price,
            total_price=unit_price * quantity,
        )
        self.db.add(item)
        await self.db.flush()
        return item

    async def update_quantity(self, item: CartItem, new_qty: int) -> CartItem:
        item.quantity = new_qty
        item.total_price = item.unit_price * new_qty
        await self.db.flush()
        return item

    async def delete_item(self, item: CartItem) -> None:
        await self.db.delete(item)
        await self.db.flush()

    async def clear_cart(self, user_id: uuid.UUID, store_id: uuid.UUID) -> None:
        await self.db.execute(
            delete(CartItem).where(
                CartItem.user_id == user_id,
                CartItem.store_id == store_id,
            )
        )
        await self.db.flush()

    async def get_cart_summary(self, user_id: uuid.UUID, store_id: uuid.UUID) -> dict:
        items = await self.get_cart(user_id, store_id)
        subtotal = sum(float(i.total_price) for i in items)
        gst = sum(
            float(i.total_price) * (float(i.product.gst_percentage) / 100)
            for i in items if i.product
        )
        discount = subtotal * 0.10
        return {
            "items": items,
            "subtotal": round(subtotal, 2),
            "gst_total": round(gst, 2),
            "discount": round(discount, 2),
            "final_total": round(subtotal + gst - discount, 2),
            "item_count": sum(i.quantity for i in items),
        }
