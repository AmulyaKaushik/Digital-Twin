from sqlalchemy.ext.asyncio import AsyncSession

from app.models.conversation import Conversation


class ConversationRepository:
    async def list(self, db: AsyncSession) -> list[Conversation]:
        _ = db
        return []
