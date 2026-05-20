import uuid
import json
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.ai_fraud_loyalty import LoyaltyTransaction
from app.models.order import Order

router = APIRouter(prefix="/loyalty", tags=["Loyalty & Rewards"])


@router.get("/points")
async def get_points(current_user: User = Depends(get_current_user)):
    return {
        "loyalty_points": current_user.loyalty_points,
        "rupee_value": round(current_user.loyalty_points * 0.25, 2),
        "message": f"You have {current_user.loyalty_points} points worth ₹{current_user.loyalty_points * 0.25:.2f}",
    }


@router.get("/history")
async def points_history(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(LoyaltyTransaction)
        .where(LoyaltyTransaction.user_id == current_user.id)
        .order_by(LoyaltyTransaction.created_at.desc())
        .limit(50)
    )
    transactions = result.scalars().all()
    return [
        {
            "type": t.transaction_type,
            "points": t.points,
            "balance_after": t.balance_after,
            "description": t.description,
            "created_at": t.created_at,
        }
        for t in transactions
    ]


@router.post("/internal/log-fraud")
async def log_fraud_event(
    user_id: str,
    event_type: str,
    risk_score: int,
    detail: dict,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Internal endpoint — called by middleware to log suspicious activity."""
    from app.models.ai_fraud_loyalty import FraudEvent
    fraud = FraudEvent(
        id=uuid.uuid4(),
        user_id=uuid.UUID(user_id) if user_id else None,
        event_type=event_type,
        risk_score=risk_score,
        activity_log=json.dumps(detail),
        ip_address=request.client.host if request.client else None,
    )
    db.add(fraud)
    await db.flush()
    return {"logged": True}
