from pathlib import Path

from pydantic_settings import BaseSettings

# Look for .env in backend/ first, then project root
_backend_dir = Path(__file__).resolve().parent
_env_file = _backend_dir / ".env"
if not _env_file.exists():
    _env_file = _backend_dir.parent / ".env"


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/amara"
    OPENAI_API_KEY: str = ""
    ELEVENLABS_API_KEY: str = ""
    TTS_PROVIDER: str = "edge"
    TTS_VOICE: str = "en-US-AriaNeural"
    SCRIPT_MODE: str = "audiobook"
    SCRIPT_FORMATTER_PROVIDER: str = "openai"
    SCRIPT_FORMATTER_MODEL: str = "gpt-4o-mini"
    MAX_FILE_SIZE_MB: int = 20
    AUDIO_DIR: str = str(_backend_dir / "audio_files")
    ALLOWED_ORIGINS: str = "http://localhost:5173,http://localhost:5174"

    class Config:
        env_file = str(_env_file)


settings = Settings()
