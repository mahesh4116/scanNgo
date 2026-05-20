import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, Text, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from app.db.base import Base


class AiChatHistory(Base):
    __tablename__ = "ai_chat_history"
    __table_args__ = (
        Index("idx_ai_chat_user_id", "user_id"),
        Index("idx_ai_chat_created_at", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    session_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)  # Groups messages in a session
    message: Mapped[str] = mapped_column(Text, nullable=False)
    ai_response: Mapped[str] = mapped_column(Text, nullable=False)
    intent: Mapped[str | None] = mapped_column(String(100), nullable=True)  # product_query / price_check / navigation
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)  # If user uploaded a product image
    tokens_used: Mapped[int] = mapped_column(default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="ai_chats")


class FraudEvent(Base):
    __tablename__ = "fraud_events"
    __table_args__ = (
        Index("idx_fraud_user_id", "user_id"),
        Index("idx_fraud_event_type", "event_type"),
        Index("idx_fraud_created_at", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    # Types: rapid_scan | duplicate_qr | cart_mismatch | suspicious_ip | abnormal_qty
    risk_score: Mapped[int] = mapped_column(default=0, nullable=False)  # 0–100
    activity_log: Mapped[str] = mapped_column(Text, nullable=False)  # JSON detail
    ip_address: Mapped[str | None] = mapped_column(String(50), nullable=True)
    device_id: Mapped[str | None] = mapped_column(String(200), nullable=True)
    resolved: Mapped[bool] = mapped_column(default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="fraud_events")


class LoyaltyTransaction(Base):
    __tablename__ = "loyalty_transactions"
    __table_args__ = (
        Index("idx_loyalty_user_id", "user_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    order_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=True)
    transaction_type: Mapped[str] = mapped_column(String(20), nullable=False)  # earn | redeem | expire | bonus
    points: Mapped[int] = mapped_column(nullable=False)  # Positive = earn, Negative = redeem
    balance_after: Mapped[int] = mapped_column(nullable=False)
    description: Mapped[str] = mapped_column(String(300), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="loyalty_transactions")
