import asyncio
import edge_tts
import os


class TTSEngine:
    def __init__(self):
        self.voice_map = {
            "English": "en-US-AriaNeural",
            "Kannada": "kn-IN-SapnaNeural"
        }

    async def _generate(self, text, voice, output_file):
        communicate = edge_tts.Communicate(text=text, voice=voice)
        await communicate.save(output_file)

    def text_to_speech(self, text, language="English", output_file="audio/output.mp3"):
        """
        Convert text into speech and save as MP3.
        """

        os.makedirs("audio", exist_ok=True)

        voice = self.voice_map.get(language, "en-US-AriaNeural")

        asyncio.run(
            self._generate(text, voice, output_file)
        )

        return output_file