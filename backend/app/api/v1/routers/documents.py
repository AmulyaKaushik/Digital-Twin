from fastapi import APIRouter, Depends

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.documents import DocumentRead
from app.services.documents import DocumentService, get_document_service

router = APIRouter()


@router.get("", response_model=list[DocumentRead])
async def list_documents(
    db: DbSession,
    current_user: CurrentUser,
    service: DocumentService = Depends(get_document_service),
) -> list[DocumentRead]:
    return await service.list_documents(db=db, current_user=current_user)
