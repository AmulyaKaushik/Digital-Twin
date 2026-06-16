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
