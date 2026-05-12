import openai

from config import settings
from services.tts.base import BaseTTSProvider


class OpenAITTSProvider(BaseTTSProvider):
    def __init__(self) -> None:
        self._client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)

    def max_chunk_size(self) -> int:
        return 4000

    def default_voice(self) -> str:
        return "nova"

    def available_voices(self) -> list[str]:
        return ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]

    def generate_chunk(self, text: str, output_path: str, voice: str) -> str:
        with self._client.audio.speech.with_streaming_response.create(
            model="tts-1", voice=voice, input=text
        ) as response:
            response.stream_to_file(output_path)
        return output_path
