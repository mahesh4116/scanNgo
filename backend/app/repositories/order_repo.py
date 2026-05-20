from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.order import Order, OrderItem
import uuid


class OrderRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, order_id: uuid.UUID) -> Order | None:
        result = await self.db.execute(select(Order).where(Order.id == order_id))
        return result.scalar_one_or_none()

    async def get_by_order_number(self, order_number: str) -> Order | None:
        result = await self.db.execute(
            select(Order).where(Order.order_number == order_number)
        )
        return result.scalar_one_or_none()

    async def get_user_orders(
        self,
        user_id: uuid.UUID,
        page: int = 1,
        limit: int = 20,
    ) -> list[Order]:
        offset = (page - 1) * limit
        result = await self.db.execute(
            select(Order)
            .where(Order.user_id == user_id)
            .order_by(Order.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_order_items(self, order_id: uuid.UUID) -> list[OrderItem]:
        result = await self.db.execute(
            select(OrderItem).where(OrderItem.order_id == order_id)
        )
        return result.scalars().all()

    async def create_order(self, order: Order) -> Order:
        self.db.add(order)
        await self.db.flush()
        return order

    async def add_order_item(self, item: OrderItem) -> OrderItem:
        self.db.add(item)
        await self.db.flush()
        return item

    async def mark_completed(self, order_id: uuid.UUID) -> None:
        from datetime import datetime
        order = await self.get_by_id(order_id)
        if order:
            order.order_status = "completed"
            order.completed_at = datetime.utcnow()
            await self.db.flush()

    async def mark_cancelled(self, order_id: uuid.UUID) -> None:
        order = await self.get_by_id(order_id)
        if order:
            order.order_status = "cancelled"
            await self.db.flush()
