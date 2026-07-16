"""
ocr_engine.py

OCR Engine using Tesseract
"""

import pytesseract
from pytesseract import Output


class OCREngine:

    def __init__(self, tesseract_path=None):
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path

    def extract_text(self, image) -> str:
        """
        Returns extracted text.
        """
        return pytesseract.image_to_string(
            image,
            lang="eng+kan"
        ).strip()

    def get_confidence(self, image) -> float:
        """
        Returns average OCR confidence.
        """
        data = pytesseract.image_to_data(
            image,
            output_type=Output.DICT,
            lang="eng+kan"
        )

        confidences = []

        for conf in data["conf"]:
            try:
                value = float(conf)
                if value > 0:
                    confidences.append(value)
            except:
                pass

        if not confidences:
            return 0

        return round(sum(confidences) / len(confidences), 2)