from PIL import Image
import cv2

from modules.image_processor import ImageProcessor

processor = ImageProcessor()

image = Image.open("sample.png")

processed = processor.preprocess(image)

cv2.imwrite("processed.png", processed)

print("Processing completed!")