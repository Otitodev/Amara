from config import settings
from services.formatter.base import SCRIPT_MODES
from services.formatter.cleanup import CleanupScriptFormatter
from services.formatter.openai_formatter import OpenAIScriptFormatter


def validate_script_mode(mode: str) -> str:
    normalized = (mode or "").strip().lower()
    if normalized not in SCRIPT_MODES:
        raise ValueError(f"Unknown script mode: {mode}. Available: {sorted(SCRIPT_MODES)}")
    return normalized


def get_script_formatter():
    if settings.SCRIPT_FORMATTER_PROVIDER == "openai" and settings.OPENAI_API_KEY:
        return OpenAIScriptFormatter()
    return CleanupScriptFormatter()


__all__ = ["CleanupScriptFormatter", "SCRIPT_MODES", "get_script_formatter", "validate_script_mode"]
