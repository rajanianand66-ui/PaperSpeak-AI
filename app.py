import streamlit as st
from PIL import Image
from modules.pdf_processor import PDFProcessor
import tempfile
from modules.image_processor import ImageProcessor
from modules.ocr_engine import OCREngine
from config import TESSERACT_PATH
from config import APP_TITLE, APP_SUBTITLE
from modules.tts_engine import TTSEngine
# ------------------------------
# Initialize
# ------------------------------
tts = TTSEngine()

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

if "extracted_text" not in st.session_state:
    st.session_state.extracted_text = ""

if "confidence" not in st.session_state:
    st.session_state.confidence = 0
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

    st.checkbox("🔊 Text to Speech", value=True, disabled=True)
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
            st.image(image, width="stretch")

        with col2:
            st.subheader("Processed Image")
            st.image(processed, clamp=True, width="stretch")

        # -----------------------------
        # Extract Text
        # -----------------------------
        if st.button("Extract Text"):

            with st.spinner("Extracting text..."):
                st.session_state.extracted_text = ocr.extract_text(processed)
                st.session_state.confidence = ocr.get_confidence(processed)

        # -----------------------------
        # Display Results
        # -----------------------------
        if st.session_state.extracted_text:

            text = st.session_state.extracted_text
            confidence = st.session_state.confidence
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

            language = st.selectbox(
                "Select Speech Language",
                ["English", "Kannada"],
                key="image_language"
            )

            if st.button("🔊 Generate Speech", key="image_tts"):

                with st.spinner("Generating speech..."):

                    audio_file = tts.text_to_speech(
                        st.session_state.extracted_text,
                        language
                    )

                st.success("Speech generated successfully!")

                st.audio(audio_file)

                with open(audio_file, "rb") as f:
                    st.download_button(
                        "⬇ Download MP3",
                        f,
                        file_name="paperspeak_audio.mp3",
                        mime="audio/mpeg"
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

        # -------------------------
        # Extract PDF Text
        # -------------------------
        if st.button("Extract PDF Text"):

            with st.spinner("Processing PDF..."):

                # Check if PDF is scanned
                if pdf_processor.is_scanned(tmp.name):

                    st.info("Scanned PDF detected. Running OCR...")

                    st.session_state.extracted_text = (
                        pdf_processor.extract_scanned_text(
                            tmp.name,
                            processor,
                            ocr
                        )
                    )

                    st.success("Scanned PDF processed successfully!")

                else:

                    st.session_state.extracted_text = (
                        pdf_processor.extract_text(tmp.name)
                    )

                    st.success("Text PDF detected.")

        # -------------------------
        # Display Extracted Text
        # -------------------------
        if st.session_state.extracted_text:

            st.text_area(
                "Extracted Text",
                st.session_state.extracted_text,
                height=400
            )

            # -------------------------
            # Text to Speech
            # -------------------------
            language = st.selectbox(
                "Select Speech Language",
                ["English", "Kannada"],
                key="pdf_language"
            )

            if st.button("🔊 Generate Speech", key="pdf_tts"):

                with st.spinner("Generating speech..."):

                    audio_file = tts.text_to_speech(
                        st.session_state.extracted_text,
                        language
                    )

                st.success("Speech generated successfully!")

                st.audio(audio_file)

                with open(audio_file, "rb") as f:

                    st.download_button(
                        "⬇ Download MP3",
                        f,
                        file_name="paperspeak_audio.mp3",
                        mime="audio/mpeg"
                    )

# ------------------------------
# Footer
# ------------------------------
st.markdown("---")
st.caption("© 2026 PaperSpeak AI | Developed by Rajani Anand")

