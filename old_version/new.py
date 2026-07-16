import streamlit as st
import pytesseract
from PIL import Image
import os, tempfile, re
import fitz
from pdf2image import convert_from_path
from gtts import gTTS
import cv2
import numpy as np
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="PaperSpeak",
    page_icon="🗣️",
    layout="wide"
)

# ---------- CLEAN LIGHT THEME WITH BLACK TEXT ----------
st.markdown("""
<style>

/* Main background */
[data-testid="stAppViewContainer"] {
    background-color: #ffffff;
}

/* Force ALL text to black */
html, body, [class*="css"]  {
    color: #000000 !important;
}

/* Headings */
h1, h2, h3, h4, h5, h6 {
    color: #000000 !important;
}

/* Sidebar background + text */
[data-testid="stSidebar"] {
    background-color: #f5f5f5;
}

[data-testid="stSidebar"] * {
    color: #000000 !important;
}

/* Card style */
.card {
    background: #ffffff;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0px 4px 10px rgba(0,0,0,0.08);
    margin-bottom: 20px;
    color: #000000;
}

/* Buttons */
.stButton button {
    background-color: #000000;
    color: white !important;
    border-radius: 8px;
    height: 45px;
    width: 100%;
    font-size: 16px;
}

.stButton button:hover {
    background-color: #333333;
}

</style>
""", unsafe_allow_html=True)


# ---------- HEADER ----------
st.title("🗣️ PaperSpeak Dashboard")
st.caption("Light Theme – OCR Document Reader with Natural Speech")


# ---------- SIDEBAR ----------
with st.sidebar:
    st.header("📊 Project Info")
    st.write("""
    ✔ OCR from Image & PDF  
    ✔ Kannada + English Support  
    ✔ Natural Text-to-Speech  
    ✔ Audio Download  
    """)


# ---------- LANGUAGE DETECTION ----------
def detect_language(text):
    if re.search(r"[\u0C80-\u0CFF]", text):
        return "kn"
    return "en"


# ---------- IMAGE PREPROCESS ----------
def preprocess_image(img):
    arr = np.array(img.convert("RGB"))
    gray = cv2.cvtColor(arr, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(
        gray, 0, 255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    return thresh


# ---------- OCR ----------
def ocr_from_image(img):
    processed = preprocess_image(img)
    return pytesseract.image_to_string(processed, lang="kan+eng")


def extract_text_from_pdf(path):
    text = ""
    with fitz.open(path) as doc:
        for page in doc:
            text += page.get_text()

    if not text.strip():
        pages = convert_from_path(path, dpi=250)
        for page in pages:
            text += ocr_from_image(page)

    return text.strip()


# ---------- TEXT TO SPEECH ----------
def generate_audio(text):
    lang = detect_language(text)
    tmpdir = tempfile.mkdtemp()
    file_path = os.path.join(tmpdir, "audio.mp3")

    tts = gTTS(text=text, lang=lang, slow=(lang == "kn"))
    tts.save(file_path)

    return file_path


# ---------- DASHBOARD LAYOUT ----------
left, right = st.columns([1, 2])

image = None
pdf_path = None


# Upload Section
with left:
    st.markdown('<div class="card">', unsafe_allow_html=True)

    uploaded = st.file_uploader(
        "Upload Image or PDF",
        type=["png", "jpg", "jpeg", "pdf"]
    )

    if uploaded:
        if uploaded.type == "application/pdf":
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
            tmp.write(uploaded.read())
            tmp.close()
            pdf_path = tmp.name
            st.success("PDF Uploaded Successfully")
        else:
            image = Image.open(uploaded)
            st.image(image, use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)


# Results Section
with right:
    st.markdown('<div class="card">', unsafe_allow_html=True)

    if st.button("Extract Text"):
        with st.spinner("Extracting text..."):
            if pdf_path:
                text = extract_text_from_pdf(pdf_path)
            elif image:
                text = ocr_from_image(image)
            else:
                text = ""

        if text:
            st.session_state["text"] = text
            st.success("Text Extracted Successfully")
        else:
            st.error("No readable text found")

    if "text" in st.session_state:
        text = st.session_state["text"]

        st.text_area("Extracted Text", text, height=250)
        st.write(f"Word Count: {len(text.split())}")

        if st.button("Generate Audio"):
            audio_file = generate_audio(text)
            st.audio(audio_file)

            with open(audio_file, "rb") as f:
                st.download_button(
                    "Download Audio",
                    f,
                    file_name="paperspeak_audio.mp3"
                )

    st.markdown('</div>', unsafe_allow_html=True)