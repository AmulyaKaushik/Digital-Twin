from fastapi import APIRouter, Depends

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.conversations import ConversationRead
from app.services.conversations import ConversationService, get_conversation_service

router = APIRouter()


@router.get("", response_model=list[ConversationRead])
async def list_conversations(
    db: DbSession,
    current_user: CurrentUser,
    service: ConversationService = Depends(get_conversation_service),
) -> list[ConversationRead]:
    return await service.list_conversations(db=db, current_user=current_user)
