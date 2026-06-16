from io import BytesIO
from pathlib import Path

from docx import Document as DocxDocument
from pypdf import PdfReader

from app.core.exceptions import EmptyFileError, ExtractionFailureError, UnsupportedFileTypeError
from app.services.text_processing import clean_extracted_text

SUPPORTED_FILE_TYPES = {"txt", "pdf", "docx"}


class FileExtractionService:
    def detect_file_type(self, filename: str) -> str:
        file_type = Path(filename).suffix.lower().lstrip(".")
        if file_type not in SUPPORTED_FILE_TYPES:
            raise UnsupportedFileTypeError("Supported file types are txt, pdf, and docx.")
        return file_type

    def extract_text(self, *, file_type: str, content: bytes) -> str:
        if not content:
            raise EmptyFileError("Uploaded file is empty.")

        try:
            if file_type == "txt":
                text = self._extract_txt(content)
            elif file_type == "pdf":
                text = self._extract_pdf(content)
            elif file_type == "docx":
                text = self._extract_docx(content)
            else:
                raise UnsupportedFileTypeError("Supported file types are txt, pdf, and docx.")
        except UnicodeDecodeError as exc:
            raise ExtractionFailureError("Unable to decode text file as UTF-8.") from exc
        except DocumentIngestionPassthrough:
            raise
        except Exception as exc:
            raise ExtractionFailureError("Unable to extract text from uploaded file.") from exc

        cleaned_text = clean_extracted_text(text)
        if not cleaned_text:
            raise EmptyFileError("Uploaded file did not contain extractable text.")
        return cleaned_text

    def _extract_txt(self, content: bytes) -> str:
        return content.decode("utf-8")

    def _extract_pdf(self, content: bytes) -> str:
        reader = PdfReader(BytesIO(content))
        return "\n\n".join(page.extract_text() or "" for page in reader.pages)

    def _extract_docx(self, content: bytes) -> str:
        document = DocxDocument(BytesIO(content))
        return "\n\n".join(paragraph.text for paragraph in document.paragraphs)


DocumentIngestionPassthrough = (
    EmptyFileError,
    ExtractionFailureError,
    UnsupportedFileTypeError,
)
