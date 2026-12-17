"""
EduMentor AI - PDF Processing Service using PyPDF
"""
import io
from typing import Dict, Any, List, Optional
from pypdf import PdfReader


class PDFProcessingError(Exception):
    """Custom exception for PDF extraction issues."""
    pass


class PDFService:
    """
    Handles PDF validation, metadata extraction, page-by-page text parsing,
    and detection of scanned / image-only documents.
    """

    @staticmethod
    def extract_pdf_data(file_bytes: bytes, filename: str) -> Dict[str, Any]:
        """
        Extracts structured text and metadata from uploaded PDF bytes.

        Returns a dictionary with:
        - filename: str
        - total_pages: int
        - pages: List[Dict[str, Any]] (page_num, text, char_count)
        - full_text: str (formatted with [Page X] markers)
        - total_chars: int
        - total_words: int
        - is_scanned_or_empty: bool
        - warning_message: Optional[str]
        """
        if not file_bytes:
            raise PDFProcessingError("Uploaded file is empty (0 bytes).")

        try:
            stream = io.BytesIO(file_bytes)
            reader = PdfReader(stream)
        except Exception as e:
            raise PDFProcessingError(f"Unable to read PDF file '{filename}'. It may be corrupted or encrypted: {str(e)}")

        total_pages = len(reader.pages)
        if total_pages == 0:
            raise PDFProcessingError(f"The PDF '{filename}' contains 0 pages.")

        extracted_pages: List[Dict[str, Any]] = []
        full_text_parts: List[str] = []
        total_chars = 0
        total_words = 0

        for i, page in enumerate(reader.pages):
            page_num = i + 1
            try:
                page_text = page.extract_text() or ""
            except Exception:
                page_text = ""

            cleaned_text = page_text.strip()
            char_count = len(cleaned_text)
            word_count = len(cleaned_text.split()) if cleaned_text else 0

            extracted_pages.append({
                "page_num": page_num,
                "text": cleaned_text,
                "char_count": char_count,
                "word_count": word_count
            })

            total_chars += char_count
            total_words += word_count

            if cleaned_text:
                full_text_parts.append(f"--- [Page {page_num}] ---\n{cleaned_text}\n")
            else:
                full_text_parts.append(f"--- [Page {page_num}] ---\n[No extractable text found on this page]\n")

        full_text = "\n".join(full_text_parts)

        # Detect scanned or image-only documents
        # If total extracted characters across the entire document is very low (< 50 chars),
        # or average chars per page is < 20, it is likely scanned / image-based.
        avg_chars_per_page = total_chars / total_pages if total_pages > 0 else 0
        is_scanned_or_empty = total_chars < 50 or (avg_chars_per_page < 20 and total_pages > 1)

        warning_message: Optional[str] = None
        if is_scanned_or_empty:
            warning_message = (
                f"⚠️ Note: '{filename}' appears to be a scanned image-only PDF or contains non-extractable text. "
                "PyPDF could not find digital text on these pages. For best results, please upload a digital PDF "
                "with selectable text or lecture notes saved directly from Word/LaTeX/Google Docs."
            )

        return {
            "filename": filename,
            "total_pages": total_pages,
            "pages": extracted_pages,
            "full_text": full_text,
            "total_chars": total_chars,
            "total_words": total_words,
            "is_scanned_or_empty": is_scanned_or_empty,
            "warning_message": warning_message
        }

    @staticmethod
    def get_document_snippet(pdf_data: Dict[str, Any], max_chars: int = 1200) -> str:
        """
        Returns a concise preview snippet of the first readable pages of the document.
        """
        for page in pdf_data.get("pages", []):
            if page.get("text"):
                text = page["text"]
                if len(text) > max_chars:
                    return text[:max_chars] + "..."
                return text
        return "[No preview text available]"
