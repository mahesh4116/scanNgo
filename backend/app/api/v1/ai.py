import uuid
import hashlib
import json
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.ai_fraud_loyalty import AiChatHistory
from app.schemas.schemas import AiChatRequest, AiChatResponse
from app.core.redis_client import get_cached_ai_response, cache_ai_response
from app.core.config import settings
from app.core.s3_client import upload_ai_image

router = APIRouter(prefix="/ai", tags=["AI Assistant"])


async def _call_gemini(prompt: str, history: list[dict] | None = None) -> str:
    """Call Gemini Flash API."""
    try:
        import httpx
        messages = []
        if history:
            for h in history[-5:]:  # Last 5 turns for context
                messages.append({"role": "user", "parts": [{"text": h["message"]}]})
                messages.append({"role": "model", "parts": [{"text": h["ai_response"]}]})
        messages.append({"role": "user", "parts": [{"text": prompt}]})

        system_prompt = (
            "You are the Scan N Go AI Shopping Assistant. "
            "Help users find products, compare prices, check availability, "
            "suggest healthier alternatives, and guide them through self-checkout. "
            "Be friendly, concise, and helpful. Always respond in the user's language."
        )

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"
                f"?key={settings.GEMINI_API_KEY}",
                json={
                    "system_instruction": {"parts": [{"text": system_prompt}]},
                    "contents": messages,
                    "generationConfig": {"maxOutputTokens": 500, "temperature": 0.7},
                },
            )
            data = response.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        return f"Sorry, I'm having trouble right now. Please try again. ({str(e)[:50]})"


@router.post("/chat", response_model=AiChatResponse)
async def chat(
    payload: AiChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session_id = payload.session_id or uuid.uuid4().hex

    # Cache check (hash the message for key)
    msg_hash = hashlib.md5(payload.message.encode()).hexdigest()
    cached = await get_cached_ai_response(msg_hash)
    if cached:
        return AiChatResponse(response=cached, session_id=session_id, intent=None)

    # Fetch conversation history for this session
    history_result = await db.execute(
        select(AiChatHistory)
        .where(
            AiChatHistory.user_id == current_user.id,
            AiChatHistory.session_id == session_id,
        )
        .order_by(AiChatHistory.created_at.asc())
        .limit(10)
    )
    history = [{"message": h.message, "ai_response": h.ai_response} for h in history_result.scalars()]

    # Call Gemini
    ai_response = await _call_gemini(payload.message, history)

    # Simple intent detection
    intent = None
    msg_lower = payload.message.lower()
    if any(k in msg_lower for k in ["price", "cost", "how much"]):
        intent = "price_query"
    elif any(k in msg_lower for k in ["find", "where", "locate"]):
        intent = "product_search"
    elif any(k in msg_lower for k in ["checkout", "pay", "qr"]):
        intent = "checkout_help"

    # Save to DB
    chat_record = AiChatHistory(
        id=uuid.uuid4(),
        user_id=current_user.id,
        session_id=session_id,
        message=payload.message,
        ai_response=ai_response,
        intent=intent,
        tokens_used=len(payload.message.split()) + len(ai_response.split()),
    )
    db.add(chat_record)
    await db.flush()

    # Cache response
    await cache_ai_response(msg_hash, ai_response, ttl=3600)

    return AiChatResponse(response=ai_response, session_id=session_id, intent=intent)


@router.post("/analyze-product")
async def analyze_product_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    """Upload a product image — AI identifies it and returns product details."""
    contents = await file.read()
    image_url = upload_ai_image(contents)
    # Future: pass image to Gemini Vision for product recognition
    return {
        "image_url": image_url,
        "message": "Image received. Product recognition coming soon.",
    }


@router.get("/history")
async def get_chat_history(
    session_id: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(AiChatHistory).where(AiChatHistory.user_id == current_user.id)
    if session_id:
        query = query.where(AiChatHistory.session_id == session_id)
    query = query.order_by(AiChatHistory.created_at.desc()).limit(50)
    result = await db.execute(query)
    chats = result.scalars().all()
    return [
        {"message": c.message, "response": c.ai_response, "intent": c.intent, "created_at": c.created_at}
        for c in chats
    ]
