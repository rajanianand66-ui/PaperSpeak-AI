from modules.tts_engine import TTSEngine

tts = TTSEngine()

tts.text_to_speech(
    "Hello Rajani! Welcome to PaperSpeak AI.",
    language="English"
)

print("Audio generated successfully!")