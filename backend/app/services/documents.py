from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import AuthenticatedUser
from app.repositories.documents import DocumentRepository
from app.schemas.documents import DocumentRead


class DocumentService:
    def __init__(self, repository: DocumentRepository) -> None:
        self.repository = repository

    async def list_documents(
        self,
        db: AsyncSession,
        current_user: AuthenticatedUser | None,
    ) -> list[DocumentRead]:
        _ = current_user
        documents = await self.repository.list(db)
        return [DocumentRead.model_validate(document) for document in documents]


def get_document_service() -> DocumentService:
    return DocumentService(repository=DocumentRepository())
