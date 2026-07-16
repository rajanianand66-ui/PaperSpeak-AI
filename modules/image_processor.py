"""
image_processor.py

Advanced image preprocessing for OCR.
"""

import cv2
import numpy as np
from PIL import Image


class ImageProcessor:

    def pil_to_cv(self, image: Image.Image):
        return cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

    def cv_to_pil(self, image):
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        return Image.fromarray(rgb)

    def resize_image(self, image, scale=2):
        h, w = image.shape[:2]
        return cv2.resize(
            image,
            (w * scale, h * scale),
            interpolation=cv2.INTER_CUBIC,
        )

    def grayscale(self, image):
        return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    def denoise(self, image):
        """
        Remove small noise while preserving text.
        """
        return cv2.fastNlMeansDenoising(image)

    def adaptive_threshold(self, image):
        """
        Better than normal threshold for uneven lighting.
        """
        return cv2.adaptiveThreshold(
            image,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            31,
            15,
        )

    def sharpen(self, image):
        """
        Sharpen characters for OCR.
        """
        kernel = np.array([
            [0, -1, 0],
            [-1, 5, -1],
            [0, -1, 0]
        ])

        return cv2.filter2D(image, -1, kernel)

    def preprocess(self, pil_image):
        """
        Complete preprocessing pipeline.
        """
        img = self.pil_to_cv(pil_image)

        img = self.resize_image(img)

        gray = self.grayscale(img)

        denoise = self.denoise(gray)

        thresh = self.adaptive_threshold(denoise)

        sharp = self.sharpen(thresh)

        return sharp