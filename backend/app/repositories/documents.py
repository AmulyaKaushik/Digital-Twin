from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document
from app.models.memory import Memory


class DocumentRepository:
    async def list(self, db: AsyncSession, user_id: UUID | None = None) -> list[Document]:
        statement = select(Document)
        if user_id is not None:
            statement = statement.where(Document.user_id == user_id)
        statement = statement.order_by(Document.upload_timestamp.desc())

        result = await db.execute(statement)
        return list(result.scalars().all())

    async def create(
        self,
        db: AsyncSession,
        *,
        document_id: UUID,
        user_id: UUID,
        filename: str,
        file_type: str,
        storage_path: str,
    ) -> Document:
        document = Document(
            id=document_id,
            user_id=user_id,
            filename=filename,
            file_type=file_type,
            storage_path=storage_path,
        )
        db.add(document)
        await db.flush()
        await db.refresh(document)
        return document

    async def create_chunks(
        self,
        db: AsyncSession,
        *,
        document_id: UUID,
        user_id: UUID,
        chunks: list[tuple[str, str, int]],
    ) -> list[Memory]:
        memories = [
            Memory(
                document_id=document_id,
                user_id=user_id,
                vector_id=chunk_id,
                content=text,
                chunk_index=chunk_index,
            )
            for chunk_id, text, chunk_index in chunks
        ]
        db.add_all(memories)
        await db.flush()
        return memories
