import streamlit as st
from PIL import Image
from modules.pdf_processor import PDFProcessor
import tempfile
from modules.image_processor import ImageProcessor
from modules.ocr_engine import OCREngine

# ------------------------------
# Initialize
# ------------------------------
processor = ImageProcessor()

ocr = OCREngine(
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

pdf_processor = PDFProcessor()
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
    "Upload Image or PDF",
    type=["jpg", "jpeg", "png", "pdf"]
)

# ------------------------------
# Process Image
# ------------------------------
if uploaded_file is not None:

    # -------------------------
    # IMAGE
    # -------------------------
    if uploaded_file.type.startswith("image"):

        image = Image.open(uploaded_file)

        processed = processor.preprocess(image)

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Original Image")
            st.image(image, use_container_width=True)

        with col2:
            st.subheader("Processed Image")
            st.image(processed, clamp=True, use_container_width=True)

        if st.button("Extract Text"):

            with st.spinner("Extracting text..."):

                text = ocr.extract_text(processed)
                confidence = ocr.get_confidence(processed)

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Words", len(text.split()))

            with col2:
                st.metric("Characters", len(text))

            with col3:
                st.metric("OCR Confidence", f"{confidence}%")

            st.text_area("OCR Result", text, height=300)

    # -------------------------
    # PDF
    # -------------------------
    elif uploaded_file.type == "application/pdf":

        st.success("PDF uploaded successfully!")

        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")

        tmp.write(uploaded_file.read())

        tmp.close()

        if st.button("Extract PDF Text"):

            with st.spinner("Processing PDF..."):

                if pdf_processor.is_scanned(tmp.name):

                    st.info("Scanned PDF detected. OCR support coming in the next step.")

                else:

                    text = pdf_processor.extract_text(tmp.name)

                    st.success("Text PDF detected.")

                    st.text_area(
                        "Extracted Text",
                        text,
                        height=400
                    )