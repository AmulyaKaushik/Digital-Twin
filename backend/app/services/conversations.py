from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import AuthenticatedUser
from app.repositories.conversations import ConversationRepository
from app.schemas.conversations import ConversationRead


class ConversationService:
    def __init__(self, repository: ConversationRepository) -> None:
        self.repository = repository

    async def list_conversations(
        self,
        db: AsyncSession,
        current_user: AuthenticatedUser | None,
    ) -> list[ConversationRead]:
        _ = current_user
        conversations = await self.repository.list(db)
        return [ConversationRead.model_validate(conversation) for conversation in conversations]


def get_conversation_service() -> ConversationService:
    return ConversationService(repository=ConversationRepository())
