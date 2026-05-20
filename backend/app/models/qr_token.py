import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, Boolean, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from app.db.base import Base


class QRToken(Base):
    """
    Signed QR exit-pass token.
    - Generated after successful payment
    - HMAC-SHA256 signed with QR_SECRET_KEY
    - One-time use (validated + deleted in Redis atomically)
    - Also persisted here for audit/fraud trail
    """
    __tablename__ = "qr_tokens"
    __table_args__ = (
        Index("idx_qr_tokens_order_id", "order_id"),
        Index("idx_qr_tokens_used", "is_used"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=False)
    token_hash: Mapped[str] = mapped_column(String(500), unique=True, nullable=False, index=True)
    is_used: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    scanned_by: Mapped[str | None] = mapped_column(String(100), nullable=True)  # Gate device ID
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    order = relationship("Order", back_populates="qr_tokens")
