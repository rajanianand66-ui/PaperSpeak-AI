import streamlit as st
from PIL import Image
from modules.pdf_processor import PDFProcessor
import tempfile
from modules.image_processor import ImageProcessor
from modules.ocr_engine import OCREngine
from config import TESSERACT_PATH
from config import POPPLER_PATH, PDF_DPI
from config import APP_TITLE, APP_SUBTITLE
# ------------------------------
# Initialize
# ------------------------------
processor = ImageProcessor()

ocr = OCREngine(TESSERACT_PATH)

pdf_processor = PDFProcessor()

# ------------------------------
# Page Config
# ------------------------------
st.set_page_config(
    page_title="PaperSpeak AI",
    layout="wide"
)

# ------------------------------
# Header
# ------------------------------
st.title("📄 PaperSpeak AI")
st.caption("Intelligent Multilingual Document Reader & Learning Assistant")

st.markdown("---")

# ------------------------------
# Sidebar
# ------------------------------
with st.sidebar:

    st.header("📂 Upload")

    uploaded_file = st.file_uploader(
        "Choose an Image or PDF",
        type=["jpg", "jpeg", "png", "pdf"]
    )

    st.markdown("---")

    st.subheader("🚀 Upcoming Features")

    st.checkbox("🔊 Text to Speech", disabled=True)
    st.checkbox("🤖 AI Summary", disabled=True)
    st.checkbox("🌍 Translation", disabled=True)
    st.checkbox("🧠 Flashcards", disabled=True)

# ------------------------------
# Process Uploaded File
# ------------------------------
if uploaded_file is not None:

    # ==========================
    # IMAGE
    # ==========================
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
                reading_time = max(1, len(text.split()) // 200)

            st.subheader("📊 OCR Statistics")

            metric1, metric2, metric3, metric4 = st.columns(4)

            with metric1:
                st.metric("Words", len(text.split()))

            with metric2:
                st.metric("Characters", len(text))

            with metric3:
                st.metric("Confidence", f"{confidence}%")

            with metric4:
                st.metric("Reading Time", f"{reading_time} min")

            st.subheader("📄 Extracted Text")

            st.text_area(
                "",
                text,
                height=300,
                label_visibility="collapsed"
            )

    # ==========================
    # PDF
    # ==========================
    elif uploaded_file.type == "application/pdf":

        st.success("PDF uploaded successfully!")

        tmp = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        )

        tmp.write(uploaded_file.read())
        tmp.close()

        if st.button("Extract PDF Text"):

            with st.spinner("Processing PDF..."):

                if pdf_processor.is_scanned(tmp.name):

                    st.info("Scanned PDF detected. Running OCR...")

                    text = pdf_processor.extract_scanned_text(
                        tmp.name,
                        processor,
                        ocr
                    )

                    st.success("Scanned PDF processed successfully!")

                    st.text_area(
                        "Extracted Text",
                        text,
                        height=400
                    )

                else:

                    text = pdf_processor.extract_text(tmp.name)

                    st.success("Text PDF detected.")

                    st.text_area(
                        "Extracted Text",
                        text,
                        height=400
                    )

# ------------------------------
# Footer
# ------------------------------
st.title(APP_TITLE)
st.caption(APP_SUBTITLE)