"""
QR Token Repository — CRUD for QR exit-pass tokens.
Handles creation, lookup by token hash, and marking as used.
"""
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.qr_token import QRToken
import uuid


class QRRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        order_id: uuid.UUID,
        token_hash: str,
        expires_at: datetime,
    ) -> QRToken:
        qr = QRToken(
            id=uuid.uuid4(),
            order_id=order_id,
            token_hash=token_hash,
            expires_at=expires_at,
            is_used=False,
        )
        self.db.add(qr)
        await self.db.flush()
        return qr

    async def get_by_token_hash(self, token_hash: str) -> QRToken | None:
        """Lookup using idx_qr_tokens_token_hash index."""
        result = await self.db.execute(
            select(QRToken).where(QRToken.token_hash == token_hash)
        )
        return result.scalar_one_or_none()

    async def get_by_order_id(self, order_id: uuid.UUID) -> list[QRToken]:
        result = await self.db.execute(
            select(QRToken)
            .where(QRToken.order_id == order_id)
            .order_by(QRToken.created_at.desc())
        )
        return result.scalars().all()

    async def mark_used(
        self,
        token: QRToken,
        gate_device_id: str | None = None,
    ) -> QRToken:
        token.is_used = True
        token.used_at = datetime.utcnow()
        token.scanned_by = gate_device_id
        await self.db.flush()
        return token

    async def is_valid(self, token: QRToken) -> bool:
        """Check token is unused and not expired."""
        return not token.is_used and token.expires_at > datetime.utcnow()

    async def cleanup_expired(self) -> int:
        """Delete tokens that are expired and unused (maintenance task)."""
        from sqlalchemy import delete
        result = await self.db.execute(
            delete(QRToken).where(
                QRToken.is_used == False,  # noqa: E712
                QRToken.expires_at < datetime.utcnow(),
            )
        )
        await self.db.flush()
        return result.rowcount
