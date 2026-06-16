from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class DocumentErrorResponse(BaseModel):
    detail: str
    error_code: str


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    filename: str
    file_type: str
    upload_timestamp: datetime
    storage_path: str


class DocumentUploadResponse(BaseModel):
    document: DocumentRead
    chunks_stored: int
