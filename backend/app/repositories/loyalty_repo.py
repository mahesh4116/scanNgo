from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.ai_fraud_loyalty import LoyaltyTransaction, FraudEvent
from app.models.user import User
import uuid
import json


class LoyaltyRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def earn_points(
        self,
        user: User,
        points: int,
        order_id: uuid.UUID | None,
        description: str,
    ) -> LoyaltyTransaction:
        user.loyalty_points += points
        txn = LoyaltyTransaction(
            id=uuid.uuid4(),
            user_id=user.id,
            order_id=order_id,
            transaction_type="earn",
            points=points,
            balance_after=user.loyalty_points,
            description=description,
        )
        self.db.add(txn)
        await self.db.flush()
        return txn

    async def redeem_points(
        self,
        user: User,
        points: int,
        order_id: uuid.UUID | None,
        description: str,
    ) -> LoyaltyTransaction:
        if user.loyalty_points < points:
            raise ValueError("Insufficient loyalty points")
        user.loyalty_points -= points
        txn = LoyaltyTransaction(
            id=uuid.uuid4(),
            user_id=user.id,
            order_id=order_id,
            transaction_type="redeem",
            points=-points,
            balance_after=user.loyalty_points,
            description=description,
        )
        self.db.add(txn)
        await self.db.flush()
        return txn

    async def get_history(self, user_id: uuid.UUID, limit: int = 50) -> list[LoyaltyTransaction]:
        result = await self.db.execute(
            select(LoyaltyTransaction)
            .where(LoyaltyTransaction.user_id == user_id)
            .order_by(LoyaltyTransaction.created_at.desc())
            .limit(limit)
        )
        return result.scalars().all()


class FraudRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def log_event(
        self,
        event_type: str,
        risk_score: int,
        detail: dict,
        user_id: uuid.UUID | None = None,
        ip_address: str | None = None,
        device_id: str | None = None,
    ) -> FraudEvent:
        """
        event_type options:
        - rapid_scan       : User scanning too fast (potential tag switching)
        - duplicate_qr     : Same QR used twice
        - cart_mismatch    : Scanned items ≠ checkout items
        - abnormal_qty     : Quantity spike (100 units in one scan)
        - suspicious_ip    : Multiple accounts from same IP
        """
        event = FraudEvent(
            id=uuid.uuid4(),
            user_id=user_id,
            event_type=event_type,
            risk_score=risk_score,
            activity_log=json.dumps(detail),
            ip_address=ip_address,
            device_id=device_id,
        )
        self.db.add(event)
        await self.db.flush()
        return event

    async def get_user_risk_score(self, user_id: uuid.UUID) -> int:
        """Returns max recent risk score for a user."""
        result = await self.db.execute(
            select(FraudEvent)
            .where(FraudEvent.user_id == user_id, FraudEvent.resolved == False)
            .order_by(FraudEvent.created_at.desc())
            .limit(10)
        )
        events = result.scalars().all()
        if not events:
            return 0
        return max(e.risk_score for e in events)
