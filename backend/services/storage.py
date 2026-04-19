import shutil
from pathlib import Path

from config import settings

AUDIO_DIR = Path(settings.AUDIO_DIR)
AUDIO_DIR.mkdir(parents=True, exist_ok=True)


def save_audio(local_path: str, key: str) -> str:
    dest = AUDIO_DIR / key
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(local_path, dest)
    return key


def get_audio_path(key: str) -> Path | None:
    path = AUDIO_DIR / key
    return path if path.exists() else None


def delete_audio(key: str) -> None:
    path = AUDIO_DIR / key
    path.unlink(missing_ok=True)
