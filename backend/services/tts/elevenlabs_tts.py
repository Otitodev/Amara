from elevenlabs.client import ElevenLabs

from config import settings
from services.tts.base import BaseTTSProvider

VOICE_IDS = {
    "Rachel": "21m00Tcm4TlvDq8ikWAM",
    "Adam": "pNInz6obpgDQGcFmaJgB",
    "Bella": "EXAVITQu4vr4xnSDxMaL",
    "Antoni": "ErXwobaYiN019PkySvjV",
    "Elli": "MF3mGyEYCl7XYWbV9V6O",
    "Josh": "TxGEqnHWrfWFTfGW9XjX",
    "Arnold": "VR6AewLTigWG4xSOukaG",
    "Domi": "AZnzlk1XvdvUeBnXmlld",
    "Micheal": "ljX1ZrXuDIIRVcmiVSyR",
}


class ElevenLabsTTSProvider(BaseTTSProvider):
    def max_chunk_size(self) -> int:
        return 4000

    def default_voice(self) -> str:
        return "Rachel"

    def available_voices(self) -> list[str]:
        return list(VOICE_IDS.keys())

    def generate_chunk(self, text: str, output_path: str, voice: str) -> str:
        voice_id = VOICE_IDS.get(voice, VOICE_IDS[self.default_voice()])
        client = ElevenLabs(api_key=settings.ELEVENLABS_API_KEY)
        audio_stream = client.text_to_speech.convert(
            voice_id=voice_id,
            model_id="eleven_multilingual_v2",
            output_format="mp3_44100_128",
            text=text,
        )
        with open(output_path, "wb") as f:
            for chunk in audio_stream:
                if chunk:
                    f.write(chunk)
        return output_path
