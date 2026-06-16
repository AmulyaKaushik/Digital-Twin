import re
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import EmptyFileError
from app.core.security import AuthenticatedUser
from app.repositories.documents import DocumentRepository
from app.repositories.users import UserRepository
from app.schemas.documents import DocumentRead, DocumentUploadResponse
from app.services.embeddings import EmbeddingService
from app.services.file_extraction import FileExtractionService
from app.services.text_processing import split_text_into_chunks
from app.services.vector_store import VectorStoreService


class DocumentService:
    def __init__(
        self,
        repository: DocumentRepository,
        user_repository: UserRepository,
        extraction_service: FileExtractionService,
        embedding_service: EmbeddingService,
        vector_store_service: VectorStoreService,
    ) -> None:
        self.repository = repository
        self.user_repository = user_repository
        self.extraction_service = extraction_service
        self.embedding_service = embedding_service
        self.vector_store_service = vector_store_service

    async def list_documents(
        self,
        db: AsyncSession,
        current_user: AuthenticatedUser | None,
    ) -> list[DocumentRead]:
        user_id = self._resolve_user_id(current_user)
        documents = await self.repository.list(db, user_id=user_id)
        return [DocumentRead.model_validate(document) for document in documents]

    async def upload_document(
        self,
        db: AsyncSession,
        current_user: AuthenticatedUser | None,
        file: UploadFile,
    ) -> DocumentUploadResponse:
        if not file.filename:
            raise EmptyFileError("Uploaded file must include a filename.")

        file_type = self.extraction_service.detect_file_type(file.filename)
        content = await file.read()
        text = self.extraction_service.extract_text(file_type=file_type, content=content)

        user_id = self._resolve_user_id(current_user)
        user_email = current_user.email if current_user and current_user.email else settings.default_user_email
        await self.user_repository.ensure_user(db, user_id=user_id, email=user_email)

        document_id = uuid4()
        safe_filename = self._safe_filename(file.filename)
        storage_path = self._store_upload(
            user_id=str(user_id),
            document_id=str(document_id),
            filename=safe_filename,
            content=content,
        )

        chunks = split_text_into_chunks(text, document_id=str(document_id))
        if not chunks:
            raise EmptyFileError("Uploaded file did not contain extractable text chunks.")

        embeddings = await self.embedding_service.embed_texts([chunk.text for chunk in chunks])
        await self.vector_store_service.upsert_chunks(
            chunks=chunks,
            embeddings=embeddings,
            document_id=str(document_id),
            user_id=str(user_id),
            source_filename=safe_filename,
        )

        document = await self.repository.create(
            db,
            document_id=document_id,
            user_id=user_id,
            filename=safe_filename,
            file_type=file_type,
            storage_path=storage_path,
        )
        await self.repository.create_chunks(
            db,
            document_id=document_id,
            user_id=user_id,
            chunks=[(chunk.chunk_id, chunk.text, chunk.chunk_index) for chunk in chunks],
        )
        await db.commit()
        await db.refresh(document)

        return DocumentUploadResponse(
            document=DocumentRead.model_validate(document),
            chunks_stored=len(chunks),
        )

    def _resolve_user_id(self, current_user: AuthenticatedUser | None):
        if current_user is not None:
            return current_user.id
        return settings.default_user_id

    def _store_upload(self, *, user_id: str, document_id: str, filename: str, content: bytes) -> str:
        upload_dir = Path(settings.upload_root) / user_id
        upload_dir.mkdir(parents=True, exist_ok=True)
        storage_path = upload_dir / f"{document_id}_{filename}"
        storage_path.write_bytes(content)
        return str(storage_path)

    def _safe_filename(self, filename: str) -> str:
        name = Path(filename).name
        sanitized = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._")
        return sanitized or "upload"


def get_document_service() -> DocumentService:
    return DocumentService(
        repository=DocumentRepository(),
        user_repository=UserRepository(),
        extraction_service=FileExtractionService(),
        embedding_service=EmbeddingService(),
        vector_store_service=VectorStoreService(),
    )
