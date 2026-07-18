"""
pdf_processor.py

Handles PDF text extraction and scanned PDF detection.
"""

import fitz  # PyMuPDF
from pdf2image import convert_from_path
from PIL import Image
from config import POPPLER_PATH, PDF_DPI

class PDFProcessor:
    """
    PDF processing class.
    """

    def extract_text(self, pdf_path: str) -> str:
        """
        Extract text directly from a text-based PDF.
        """

        text = ""

        with fitz.open(pdf_path) as pdf:
            for page in pdf:
                text += page.get_text()

        return text.strip()

    def is_scanned(self, pdf_path: str) -> bool:
        """
        Returns True if PDF contains no selectable text.
        """

        text = self.extract_text(pdf_path)

        return len(text) == 0

    def pdf_to_images(self, pdf_path: str):
        """
        Convert PDF pages into PIL Images.
        """

        return convert_from_path(
            pdf_path,
            dpi=PDF_DPI,
            poppler_path=POPPLER_PATH
        )

    def extract_scanned_text(self, pdf_path, processor, ocr):
        """
        Extract text from a scanned PDF using OCR.
        """

        pages = self.pdf_to_images(pdf_path)

        extracted_text = ""

        for page_number, page in enumerate(pages, start=1):

            # Preprocess image
            processed = processor.preprocess(page)

            # OCR
            text = ocr.extract_text(processed)

            extracted_text += f"\n\n===== Page {page_number} =====\n\n"
            extracted_text += text

        return extracted_text.strip()