import streamlit as st
import pytesseract
from PIL import Image
import cv2, numpy as np, os, tempfile, asyncio, base64
import pyttsx3
from pdf2image import convert_from_path
import fitz
import re
from langdetect import detect

# Optional online TTS (Edge)
try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except:
    EDGE_TTS_AVAILABLE = False

# Optional audio conversion
try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except:
    PYDUB_AVAILABLE = False

# If Tesseract is not in PATH, set it here:
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


# ---------- OCR ----------
def preprocess_image_for_ocr(pil_image):
    arr = np.array(pil_image.convert("RGB"))
    img = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(
        gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    return thresh


def ocr_from_image(pil_image, lang="eng+kan"):
    processed = preprocess_image_for_ocr(pil_image)
    text = pytesseract.image_to_string(processed, lang=lang)
    return text.strip()


def extract_text_from_pdf(pdf_path, lang="eng+kan"):
    text = ""
    try:
        # 1) Try direct text extraction
        with fitz.open(pdf_path) as doc:
            for page in doc:
                text += page.get_text()
        if text.strip():
            return text

        # 2) Fallback: convert each page to image and OCR
        pages = convert_from_path(pdf_path, dpi=300)
        for i, page_image in enumerate(pages):
            st.write(f"OCR page {i+1}/{len(pages)}...")
            text += "\n" + ocr_from_image(page_image, lang)
    except Exception as e:
        st.error(f"PDF extraction error: {e}")
    return text.strip()


# ---------- TTS ----------
def tts_offline_save_wav(text, out_path, rate=180):
    engine = pyttsx3.init()
    engine.setProperty("rate", rate)
    engine.save_to_file(text, out_path)
    engine.runAndWait()
    return out_path


async def tts_edge_save_mp3(text, voice_name, out_path):
    communicate = edge_tts.Communicate(text, voice=voice_name)
    await communicate.save(out_path)


def is_internet_available():
    import socket
    try:
        socket.create_connection(("8.8.8.8", 53), timeout=2)
        return True
    except:
        return False


def download_button(file_path, label):
    with open(file_path, "rb") as f:
        data = f.read()
    b64 = base64.b64encode(data).decode()
    href = f'<a href="data:application/octet-stream;base64,{b64}" download="{os.path.basename(file_path)}">{label}</a>'
    st.markdown(href, unsafe_allow_html=True)


# ---------- Auto-detect language ----------
def detect_language(text):
    try:
        lang = detect(text)
        if lang in ["kn", "en"]:
            return lang
        # Fallback: check Kannada Unicode range
        if re.search(r"[\u0C80-\u0CFF]", text):
            return "kn"
        return "en"
    except:
        if re.search(r"[\u0C80-\u0CFF]", text):
            return "kn"
        return "en"


# ---------- Streamlit UI ----------
st.set_page_config(page_title="Paperspeak", page_icon="🗣️", layout="wide")
st.title("🗣️ Paperspeak")

uploaded = st.file_uploader(
    "Upload an Image or PDF (Kannada/English supported)",
    type=["png", "jpg", "jpeg", "pdf"],
)

image = None
pdf_path = None
text = ""

if uploaded:
    if uploaded.type == "application/pdf":
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        tmp.write(uploaded.read())
        tmp.close()
        pdf_path = tmp.name
        st.info("📄 PDF uploaded successfully.")
    else:
        image = Image.open(uploaded)
        st.image(image, caption="Uploaded Image", use_container_width=True)

if st.button("Extract Text"):
    with st.spinner("Extracting text..."):
        if pdf_path:
            text = extract_text_from_pdf(pdf_path, lang="eng+kan")
        elif image:
            text = ocr_from_image(image, lang="eng+kan")

        if text:
            detected = detect_language(text)
            st.session_state["text"] = text
            st.session_state["lang"] = detected
            st.success(
                f"✅ Text extracted. Detected Language: {'Kannada' if detected == 'kn' else 'English'}"
            )
            st.text_area("Extracted Text", text, height=300)
        else:
            st.warning("No readable text detected.")


# ---------- Text → Speech (online + offline) ----------
if "text" in st.session_state:
    text = st.session_state["text"]
    lang = st.session_state.get("lang", "en")

    st.markdown("## 🔊 Text to Speech")

    rate = st.slider("Offline speech rate", 100, 300, 180)

    if st.button("Generate Audio"):
        with st.spinner("Generating audio..."):

            # Choose voice based on detected language
            if lang == "kn":
                voice_name = "kn-IN-SapnaNeural"
            else:
                voice_name = "en-IN-NeerjaNeural"

            internet = is_internet_available()
            tmpdir = tempfile.mkdtemp()

            def generate_audio(content_text, filename):
                out_wav = os.path.join(tmpdir, filename + ".wav")
                out_mp3 = os.path.join(tmpdir, filename + ".mp3")

                # ---------- Try ONLINE TTS first ----------
                if internet and EDGE_TTS_AVAILABLE:
                    try:
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                        loop.run_until_complete(
                            tts_edge_save_mp3(content_text, voice_name, out_mp3)
                        )
                        st.success("✅ Online TTS (Edge) used.")
                        st.audio(out_mp3, format="audio/mp3")
                        download_button(out_mp3, f"⬇️ Download {filename}.mp3")
                        return  # success, no need for offline
                    except Exception as e:
                        st.warning("⚠️ Online TTS failed, switching to offline voice.")
                        st.error(f"Online TTS error: {e}")

                # ---------- Always fall back to OFFLINE TTS ----------
                try:
                    tts_offline_save_wav(content_text, out_wav, rate)

                    if PYDUB_AVAILABLE:
                        # Optional: convert WAV -> MP3
                        AudioSegment.from_wav(out_wav).export(out_mp3, format="mp3")
                        st.success("✅ Offline TTS (pyttsx3 + pydub) used.")
                        st.audio(out_mp3, format="audio/mp3")
                        download_button(out_mp3, f"⬇️ Download {filename}.mp3")
                    else:
                        st.success("✅ Offline TTS (pyttsx3, WAV only) used.")
                        st.audio(out_wav, format="audio/wav")
                        download_button(out_wav, f"⬇️ Download {filename}.wav")

                except Exception as e:
                    st.error(f"Offline TTS error (pyttsx3): {e}")

            st.markdown("### 🎧 Extracted Text Audio")
            generate_audio(text, "extracted_audio")
