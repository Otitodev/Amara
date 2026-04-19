import asyncio

import edge_tts

from services.tts.base import BaseTTSProvider


class EdgeTTSProvider(BaseTTSProvider):
    def max_chunk_size(self) -> int:
        return 5000

    def default_voice(self) -> str:
        return "en-US-AriaNeural"

    def available_voices(self) -> list[str]:
        return [
            "en-US-AriaNeural",
            "en-US-GuyNeural",
            "en-US-JennyNeural",
            "en-GB-SoniaNeural",
            "en-GB-RyanNeural",
        ]

    def generate_chunk(self, text: str, output_path: str, voice: str) -> str:
        communicate = edge_tts.Communicate(text, voice)
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None

        if loop and loop.is_running():
            new_loop = asyncio.new_event_loop()
            try:
                new_loop.run_until_complete(communicate.save(output_path))
            finally:
                new_loop.close()
        else:
            asyncio.run(communicate.save(output_path))
        return output_path
