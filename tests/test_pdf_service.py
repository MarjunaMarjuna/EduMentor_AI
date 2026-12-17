"""
Unit tests for EduMentor AI - PDF Service and Processing
"""
import io
import unittest
from pypdf import PdfWriter
from services.pdf_service import PDFService, PDFProcessingError


class TestPDFService(unittest.TestCase):
    """Test suite for PDFService parsing and validation."""

    def _create_dummy_pdf(self, pages_text: list[str]) -> bytes:
        """Helper to create an in-memory PDF with text pages."""
        writer = PdfWriter()
        for text in pages_text:
            page = writer.add_blank_page(width=300, height=300)
            # Note: add_blank_page creates an empty page without fonts.
            # In pypdf, adding text programmatically without fonts is limited,
            # but we can test empty/blank handling and corruption.
        buffer = io.BytesIO()
        writer.write(buffer)
        return buffer.getvalue()

    def test_empty_bytes_raises_error(self):
        """Empty byte payload should raise PDFProcessingError."""
        with self.assertRaises(PDFProcessingError):
            PDFService.extract_pdf_data(b"", "empty.pdf")

    def test_corrupted_pdf_raises_error(self):
        """Corrupted payload should raise PDFProcessingError."""
        with self.assertRaises(PDFProcessingError):
            PDFService.extract_pdf_data(b"not a valid pdf header", "corrupt.pdf")

    def test_blank_pdf_scanned_detection(self):
        """Blank PDF pages should be flagged as is_scanned_or_empty."""
        pdf_bytes = self._create_dummy_pdf(["", ""])
        result = PDFService.extract_pdf_data(pdf_bytes, "blank.pdf")
        self.assertEqual(result["total_pages"], 2)
        self.assertTrue(result["is_scanned_or_empty"])
        self.assertIsNotNone(result["warning_message"])


if __name__ == "__main__":
    unittest.main()
