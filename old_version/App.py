import streamlit as st
import pytesseract
from PIL import Image
import os
import tempfile
import re
import fitz
from pdf2image import convert_from_path
from gtts import gTTS
import cv2
import numpy as np


# ---------------- TESSERACT SETUP ----------------
if os.name == "nt":
    tesseract_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if os.path.exists(tesseract_path):
        pytesseract.pytesseract.tesseract_cmd = tesseract_path


# ---------------- TEXT CLEANING ----------------
def clean_text(text):
    text = text.replace("\n", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def clean_kannada(text):
    text = text.replace("\n", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# ---------------- LANGUAGE DETECTION ----------------
def detect_language(text):
    if re.search(r"[\u0C80-\u0CFF]", text):
        return "kn"
    return "en"


# ---------------- IMAGE PREPROCESSING (IMPORTANT FOR KANNADA) ----------------
def preprocess_image(img):
    arr = np.array(img.convert("RGB"))
    gray = cv2.cvtColor(arr, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(
        gray, 0, 255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    return thresh


# ---------------- OCR IMAGE ----------------
def ocr_from_image(pil_image):
    try:
        processed = preprocess_image(pil_image)
        text = pytesseract.image_to_string(processed, lang="kan+eng")

        if not text.strip():
            text = pytesseract.image_to_string(processed, lang="eng")

        return clean_text(text)

    except Exception as e:
        st.error(f"OCR Error: {e}")
        return ""


# ---------------- OCR PDF ----------------
def extract_text_from_pdf(pdf_path):
    text = ""

    try:
        # Try direct extraction first
        with fitz.open(pdf_path) as doc:
            for page in doc:
                text += page.get_text()

        if text.strip():
            return clean_text(text)

        # OCR fallback
        pages = convert_from_path(pdf_path, dpi=250)
        progress = st.progress(0)

        for i, page in enumerate(pages):
            text += "\n" + ocr_from_image(page)
            progress.progress((i + 1) / len(pages))

    except Exception as e:
        st.error(f"PDF extraction error: {e}")

    return clean_text(text)


# ---------------- SPLIT TEXT FOR gTTS ----------------
def split_text(text, max_len=3500):
    chunks = []
    while len(text) > max_len:
        split_at = text.rfind(" ", 0, max_len)
        if split_at == -1:
            split_at = max_len
        chunks.append(text[:split_at])
        text = text[split_at:]
    chunks.append(text)
    return chunks


# ---------------- GENERATE AUDIO ----------------
def generate_audio(text):
    language = detect_language(text)

    if language == "kn":
        text = clean_kannada(text)
        # Remove English words inside Kannada speech
        text = re.sub(r"[A-Za-z]+", "", text)
        slow_mode = True
    else:
        text = clean_text(text)
        slow_mode = False

    chunks = split_text(text)

    tmpdir = tempfile.mkdtemp()
    final_audio = os.path.join(tmpdir, "full_audio.mp3")

    combined_audio = b""

    for chunk in chunks:
        tts = gTTS(text=chunk, lang=language, slow=slow_mode)
        temp_file = os.path.join(tmpdir, "temp.mp3")
        tts.save(temp_file)

        with open(temp_file, "rb") as f:
            combined_audio += f.read()

        os.remove(temp_file)

    with open(final_audio, "wb") as f:
        f.write(combined_audio)

    return final_audio


# ---------------- STREAMLIT UI ----------------
st.set_page_config(page_title="PaperSpeak Pro", page_icon="🗣️")
st.title("🗣️ PaperSpeak – OCR Document Reader")

uploaded = st.file_uploader(
    "Upload Image or PDF",
    type=["png", "jpg", "jpeg", "pdf"]
)

image = None
pdf_path = None

if uploaded:
    if uploaded.type == "application/pdf":
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        tmp.write(uploaded.read())
        tmp.close()
        pdf_path = tmp.name
        st.success("PDF uploaded successfully.")
    else:
        image = Image.open(uploaded)
        st.image(image, use_container_width=True)


# ---------------- EXTRACT TEXT ----------------
if st.button("Extract Text"):
    extracted_text = ""

    with st.spinner("Extracting text..."):
        if pdf_path:
            extracted_text = extract_text_from_pdf(pdf_path)
        elif image:
            extracted_text = ocr_from_image(image)

    if extracted_text:
        st.session_state["text"] = extracted_text
        st.success("Text extracted successfully.")
    else:
        st.error("No readable text found.")


# ---------------- DISPLAY TEXT + AUDIO ----------------
if "text" in st.session_state:
    text = st.session_state["text"]

    st.text_area("Extracted Text", text, height=250)
    st.info(f"Word Count: {len(text.split())}")

    if st.button("Generate Natural Audio"):
        with st.spinner("Generating audio..."):
            audio_file = generate_audio(text)

        if audio_file:
            st.audio(audio_file)

            with open(audio_file, "rb") as f:
                st.download_button(
                    "Download Audio",
                    f,
                    file_name="full_audio.mp3"
                )

            st.success("Audio generated successfully.")