"""
Fraud Detection API — endpoint for reporting suspicious activity
and retrieving a user's current risk score.
Also integrates with fraud middleware for rate-limit violations.
"""
import uuid
import json
from fastapi import APIRouter, Depends, Request, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.ai_fraud_loyalty import FraudEvent
from app.repositories import FraudRepository
from app.schemas.schemas import FraudReportRequest, FraudScoreResponse

router = APIRouter(prefix="/fraud", tags=["Fraud Detection"])


@router.post("/report", status_code=201)
async def report_fraud_event(
    payload: FraudReportRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Report a suspicious activity event.
    Can be triggered internally by other endpoints (e.g., rapid scans, QR reuse).

    Event types:
    - rapid_scan       : User scanning products too fast (potential tag switching)
    - duplicate_qr     : Same QR token used more than once
    - cart_mismatch    : Items in cart don't match scanned items
    - abnormal_qty     : Unusually high quantity (e.g., 100 units)
    - suspicious_ip    : Multiple accounts from same IP
    """
    repo = FraudRepository(db)
    event = await repo.log_event(
        event_type=payload.event_type,
        risk_score=payload.risk_score,
        detail=payload.detail,
        user_id=current_user.id,
        ip_address=request.client.host if request.client else None,
        device_id=payload.device_id,
    )
    return {
        "logged": True,
        "event_id": str(event.id),
        "event_type": event.event_type,
        "risk_score": event.risk_score,
    }


@router.get("/my-score", response_model=FraudScoreResponse)
async def get_my_risk_score(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Returns the user's current fraud risk score (0–100).
    Score is the max risk_score from last 10 unresolved events.
    A score > 80 should trigger additional verification.
    """
    repo = FraudRepository(db)
    score = await repo.get_user_risk_score(current_user.id)

    # Risk level labels
    if score == 0:
        level = "clean"
    elif score < 30:
        level = "low"
    elif score < 60:
        level = "medium"
    elif score < 80:
        level = "high"
    else:
        level = "critical"

    return FraudScoreResponse(
        user_id=current_user.id,
        risk_score=score,
        risk_level=level,
        message=f"Your account risk level is {level}.",
    )


@router.get("/my-events")
async def get_my_fraud_events(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """View fraud events associated with your account (for transparency)."""
    result = await db.execute(
        select(FraudEvent)
        .where(FraudEvent.user_id == current_user.id)
        .order_by(FraudEvent.created_at.desc())
        .limit(20)
    )
    events = result.scalars().all()
    return [
        {
            "event_type": e.event_type,
            "risk_score": e.risk_score,
            "resolved": e.resolved,
            "created_at": e.created_at,
        }
        for e in events
    ]
