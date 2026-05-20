"""
Store Repository — CRUD operations for stores.
Uses indexed latitude/longitude for efficient nearest-store queries.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.store import Store
import uuid


class StoreRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, store_id: uuid.UUID) -> Store | None:
        result = await self.db.execute(select(Store).where(Store.id == store_id))
        return result.scalar_one_or_none()

    async def list_open(self) -> list[Store]:
        """All currently open stores."""
        result = await self.db.execute(
            select(Store).where(Store.status == "open").order_by(Store.store_name)
        )
        return result.scalars().all()

    async def list_all(self) -> list[Store]:
        result = await self.db.execute(select(Store).order_by(Store.created_at.desc()))
        return result.scalars().all()

    async def create(
        self,
        store_name: str,
        address: str,
        city: str,
        pincode: str,
        latitude: float,
        longitude: float,
        opening_time: str,
        closing_time: str,
        phone: str | None = None,
        store_image: str | None = None,
    ) -> Store:
        from datetime import time
        ot = time.fromisoformat(opening_time)
        ct = time.fromisoformat(closing_time)
        store = Store(
            id=uuid.uuid4(),
            store_name=store_name,
            address=address,
            city=city,
            pincode=pincode,
            latitude=latitude,
            longitude=longitude,
            opening_time=ot,
            closing_time=ct,
            phone=phone,
            store_image=store_image,
            status="open",
        )
        self.db.add(store)
        await self.db.flush()
        return store

    async def update_status(self, store_id: uuid.UUID, status: str) -> Store | None:
        store = await self.get_by_id(store_id)
        if store:
            store.status = status
            await self.db.flush()
        return store

    async def update_image(self, store_id: uuid.UUID, image_url: str) -> Store | None:
        store = await self.get_by_id(store_id)
        if store:
            store.store_image = image_url
            await self.db.flush()
        return store
