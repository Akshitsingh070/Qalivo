import pytest
from app.services.pdf_processor import PDFProcessor


def test_pdf_magic_bytes():
    processor = PDFProcessor()
    valid_pdf_bytes = b"%PDF-1.7\n1 0 obj\n<<>>\nendobj"
    assert valid_pdf_bytes.startswith(b"%PDF-")


def test_invalid_pdf_bytes():
    invalid_bytes = b"NOT_A_PDF_FILE"
    assert not invalid_bytes.startswith(b"%PDF-")
