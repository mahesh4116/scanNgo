"""
AI Chat History Repository — persistence for AI assistant conversations.
Groups messages by session_id for contextual responses.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.ai_fraud_loyalty import AiChatHistory
import uuid


class AiChatRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def save_chat(
        self,
        user_id: uuid.UUID,
        session_id: str,
        message: str,
        ai_response: str,
        intent: str | None = None,
        image_url: str | None = None,
        tokens_used: int = 0,
    ) -> AiChatHistory:
        chat = AiChatHistory(
            id=uuid.uuid4(),
            user_id=user_id,
            session_id=session_id,
            message=message,
            ai_response=ai_response,
            intent=intent,
            image_url=image_url,
            tokens_used=tokens_used,
        )
        self.db.add(chat)
        await self.db.flush()
        return chat

    async def get_session_history(
        self,
        user_id: uuid.UUID,
        session_id: str,
        limit: int = 10,
    ) -> list[AiChatHistory]:
        """Fetch conversation context for a specific session."""
        result = await self.db.execute(
            select(AiChatHistory)
            .where(
                AiChatHistory.user_id == user_id,
                AiChatHistory.session_id == session_id,
            )
            .order_by(AiChatHistory.created_at.asc())
            .limit(limit)
        )
        return result.scalars().all()

    async def get_user_history(
        self,
        user_id: uuid.UUID,
        session_id: str | None = None,
        limit: int = 50,
    ) -> list[AiChatHistory]:
        """All history for a user, optionally filtered by session."""
        query = select(AiChatHistory).where(AiChatHistory.user_id == user_id)
        if session_id:
            query = query.where(AiChatHistory.session_id == session_id)
        query = query.order_by(AiChatHistory.created_at.desc()).limit(limit)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_unique_sessions(self, user_id: uuid.UUID) -> list[str]:
        """List all unique session IDs for a user."""
        from sqlalchemy import distinct
        result = await self.db.execute(
            select(distinct(AiChatHistory.session_id))
            .where(AiChatHistory.user_id == user_id)
        )
        return [row[0] for row in result.fetchall()]

    async def delete_session(self, user_id: uuid.UUID, session_id: str) -> int:
        from sqlalchemy import delete
        result = await self.db.execute(
            delete(AiChatHistory).where(
                AiChatHistory.user_id == user_id,
                AiChatHistory.session_id == session_id,
            )
        )
        await self.db.flush()
        return result.rowcount
