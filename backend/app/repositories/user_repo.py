from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from app.models.user import User
from app.core.security import get_password_hash
import uuid


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        result = await self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def get_by_phone(self, phone: str) -> User | None:
        result = await self.db.execute(select(User).where(User.phone == phone))
        return result.scalar_one_or_none()

    async def create(self, full_name: str, email: str, phone: str, password: str) -> User:
        user = User(
            id=uuid.uuid4(),
            full_name=full_name,
            email=email,
            phone=phone,
            password_hash=get_password_hash(password),
        )
        self.db.add(user)
        await self.db.flush()
        return user

    async def update_points(self, user_id: uuid.UUID, delta: int) -> None:
        await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(loyalty_points=User.loyalty_points + delta)
        )

    async def update_wallet(self, user_id: uuid.UUID, delta: float) -> None:
        await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(wallet_balance=User.wallet_balance + delta)
        )
