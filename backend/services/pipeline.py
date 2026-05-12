import os
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy.orm import Session

from database import SessionLocal
from models import Conversion
from services.extractor import get_extractor
from services.formatter import get_script_formatter
from services.storage import save_audio
from services.tts import get_tts_provider

TEMP_DIR = os.path.join(tempfile.gettempdir(), "amara")


def update_status(
    db: Session,
    job_id: str,
    status: str,
    audio_storage_key: str | None = None,
    audio_duration_seconds: int | None = None,
    error_message: str | None = None,
    formatted_script: str | None = None,
    formatting_status: str | None = None,
    formatting_error_message: str | None = None,
) -> None:
    job = db.query(Conversion).filter(Conversion.id == job_id).first()
    if not job:
        return
    job.status = status
    job.updated_at = datetime.now(UTC)
    if audio_storage_key:
        job.audio_storage_key = audio_storage_key
    if audio_duration_seconds is not None:
        job.audio_duration_seconds = audio_duration_seconds
    if error_message:
        job.error_message = error_message
    if formatted_script is not None:
        job.formatted_script = formatted_script
    if formatting_status is not None:
        job.formatting_status = formatting_status
    if formatting_error_message is not None:
        job.formatting_error_message = formatting_error_message
    db.commit()


def get_audio_duration(file_path: str) -> int | None:
    try:
        import subprocess
        result = subprocess.run(
            ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", file_path],
            capture_output=True, text=True,
        )
        return int(float(result.stdout.strip()))
    except Exception:
        return None


def run_conversion(
    job_id: str,
    file_path: str,
    file_extension: str,
    tts_provider: str,
    tts_voice: str | None,
    script_mode: str,
) -> None:
    db = SessionLocal()
    audio_path = ""
    try:
        # Step 1: Extract text
        update_status(db, job_id, "extracting")
        extractor = get_extractor(file_extension)
        text = extractor.extract(file_path)

        if not text.strip():
            update_status(
                db, job_id, "failed",
                error_message="No text could be extracted from the document",
            )
            return

        # Step 2: Format script
        update_status(db, job_id, "formatting", formatting_status="processing")
        script_for_tts = text
        try:
            formatter = get_script_formatter()
            formatted_script = formatter.format_script(text, script_mode)
            if not formatted_script.strip():
                raise ValueError("Formatter returned empty script")
            script_for_tts = formatted_script
            update_status(
                db,
                job_id,
                "formatting",
                formatted_script=formatted_script,
                formatting_status="formatted",
                formatting_error_message=None,
            )
        except Exception as formatter_error:
            update_status(
                db,
                job_id,
                "formatting",
                formatted_script=text,
                formatting_status="fallback",
                formatting_error_message=str(formatter_error),
            )

        # Step 3: Generate audio
        update_status(db, job_id, "generating")
        Path(TEMP_DIR).mkdir(parents=True, exist_ok=True)
        audio_path = os.path.join(TEMP_DIR, f"{job_id}.mp3")
        provider = get_tts_provider(tts_provider)
        provider.generate_audio(script_for_tts, audio_path, voice=tts_voice)

        # Step 4: Get duration
        duration = get_audio_duration(audio_path)

        # Step 5: Store audio
        storage_key = f"{job_id}.mp3"
        save_audio(audio_path, storage_key)

        # Step 6: Update DB
        update_status(
            db, job_id, "done",
            audio_storage_key=storage_key,
            audio_duration_seconds=duration,
        )

    except Exception as e:
        update_status(db, job_id, "failed", error_message=str(e))
    finally:
        db.close()
        Path(file_path).unlink(missing_ok=True)
        if audio_path:
            Path(audio_path).unlink(missing_ok=True)
