from gtts import gTTS

from services.tts.base import BaseTTSProvider


class GTTSProvider(BaseTTSProvider):
    def max_chunk_size(self) -> int:
        return 5000

    def default_voice(self) -> str:
        return "en"

    def available_voices(self) -> list[str]:
        return ["en", "en-au", "en-uk", "en-us", "en-in"]

    def generate_chunk(self, text: str, output_path: str, voice: str) -> str:
        tts = gTTS(text=text, lang=voice)
        tts.save(output_path)
        return output_path
