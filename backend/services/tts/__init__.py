from services.tts.base import BaseTTSProvider
from services.tts.openai_tts import OpenAITTSProvider
from services.tts.edge_tts_provider import EdgeTTSProvider
from services.tts.gtts_provider import GTTSProvider
from services.tts.elevenlabs_tts import ElevenLabsTTSProvider

PROVIDERS = {
    "openai": OpenAITTSProvider,
    "edge": EdgeTTSProvider,
    "gtts": GTTSProvider,
    "elevenlabs": ElevenLabsTTSProvider,
}


def get_tts_provider(name: str = "openai") -> BaseTTSProvider:
    provider_class = PROVIDERS.get(name.lower())
    if not provider_class:
        raise ValueError(
            f"Unknown TTS provider: {name}. Available: {list(PROVIDERS.keys())}"
        )
    return provider_class()
