import pytest

from app.core.exceptions import EmptyFileError, UnsupportedFileTypeError
from app.services.file_extraction import FileExtractionService


def test_detect_file_type_rejects_unsupported_extension() -> None:
    service = FileExtractionService()

    with pytest.raises(UnsupportedFileTypeError):
        service.detect_file_type("profile.csv")


def test_extract_text_rejects_empty_file() -> None:
    service = FileExtractionService()

    with pytest.raises(EmptyFileError):
        service.extract_text(file_type="txt", content=b"")
