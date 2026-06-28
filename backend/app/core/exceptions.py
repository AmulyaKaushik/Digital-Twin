class DocumentIngestionError(Exception):
    status_code = 400
    error_code = "document_ingestion_error"

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class UnsupportedFileTypeError(DocumentIngestionError):
    status_code = 415
    error_code = "unsupported_file_type"


class EmptyFileError(DocumentIngestionError):
    status_code = 400
    error_code = "empty_file"


class ExtractionFailureError(DocumentIngestionError):
    status_code = 422
    error_code = "extraction_failure"


class EmbeddingFailureError(DocumentIngestionError):
    status_code = 502
    error_code = "embedding_failure"


class ChromaDBFailureError(DocumentIngestionError):
    status_code = 502
    error_code = "chromadb_failure"


class PersonaError(Exception):
    """Base exception for personality extraction errors."""

    status_code = 500
    error_code = "persona_error"

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class MemoriesNotFoundError(PersonaError):
    status_code = 404
    error_code = "memories_not_found"


class OpenRouterError(PersonaError):
    status_code = 502
    error_code = "openrouter_error"


class InvalidLLMResponseError(PersonaError):
    status_code = 422
    error_code = "invalid_llm_response"


class PersonaDatabaseError(PersonaError):
    status_code = 500
    error_code = "persona_database_error"
