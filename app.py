import streamlit as st
from PIL import Image

from modules.image_processor import ImageProcessor
from modules.ocr_engine import OCREngine

# ------------------------------
# Initialize
# ------------------------------
processor = ImageProcessor()

ocr = OCREngine(
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

# ------------------------------
# Page Config
# ------------------------------
st.set_page_config(
    page_title="PaperSpeak AI",
    layout="wide"
)

st.title("📄 PaperSpeak AI")
st.write("Upload an image to test OCR.")

# ------------------------------
# Upload Image
# ------------------------------
uploaded_file = st.file_uploader(
    "Choose an image",
    type=["jpg", "jpeg", "png"]
)

# ------------------------------
# Process Image
# ------------------------------
if uploaded_file is not None:

    image = Image.open(uploaded_file)

    processed = processor.preprocess(image)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Original Image")
        st.image(image, use_container_width=True)

    with col2:
        st.subheader("Processed Image")
        st.image(processed, clamp=True, use_container_width=True)

    st.divider()

    # ------------------------------
    # OCR
# ------------------------------
if st.button("Extract Text"):

    with st.spinner("Extracting text..."):

        text = ocr.extract_text(processed)
        confidence = ocr.get_confidence(processed)

    # Statistics
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Words", len(text.split()))

    with col2:
        st.metric("Characters", len(text))

    with col3:
        st.metric("OCR Confidence", f"{confidence}%")

    st.subheader("Extracted Text")

    st.text_area(
        "OCR Result",
        text,
        height=300
    )