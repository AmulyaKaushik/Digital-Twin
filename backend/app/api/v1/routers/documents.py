from fastapi import APIRouter, Depends, File, UploadFile
from fastapi.responses import JSONResponse

from app.api.dependencies import CurrentUser, DbSession
from app.core.exceptions import DocumentIngestionError
from app.schemas.documents import DocumentErrorResponse, DocumentRead, DocumentUploadResponse
from app.services.documents import DocumentService, get_document_service

router = APIRouter()


@router.get(
    "",
    response_model=list[DocumentRead],
    summary="List uploaded documents",
    description="Returns documents associated with the current user context.",
)
async def list_documents(
    db: DbSession,
    current_user: CurrentUser,
    service: DocumentService = Depends(get_document_service),
) -> list[DocumentRead]:
    return await service.list_documents(db=db, current_user=current_user)


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=201,
    summary="Upload and ingest a document",
    description=(
        "Accepts txt, pdf, or docx multipart file uploads, extracts and cleans text, "
        "stores the original file on disk, creates a PostgreSQL document record, "
        "chunks the text, generates embeddings, and stores chunks in ChromaDB."
    ),
    responses={
        400: {"model": DocumentErrorResponse, "description": "Empty file or no extractable text."},
        415: {"model": DocumentErrorResponse, "description": "Unsupported file type."},
        422: {"model": DocumentErrorResponse, "description": "Text extraction failure."},
        502: {"model": DocumentErrorResponse, "description": "Embedding or ChromaDB failure."},
    },
)
async def upload_document(
    db: DbSession,
    current_user: CurrentUser,
    file: UploadFile = File(..., description="TXT, PDF, or DOCX document to ingest."),
    service: DocumentService = Depends(get_document_service),
) -> DocumentUploadResponse | JSONResponse:
    try:
        return await service.upload_document(db=db, current_user=current_user, file=file)
    except DocumentIngestionError as exc:
        await db.rollback()
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message, "error_code": exc.error_code},
        )
