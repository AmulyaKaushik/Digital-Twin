from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document


class DocumentRepository:
    async def list(self, db: AsyncSession) -> list[Document]:
        _ = db
        return []
