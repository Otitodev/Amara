import os
import tempfile
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from config import settings
from database import get_db
from models import Conversion
from schemas import UploadResponse
from services.pipeline import run_conversion
from services.tts import PROVIDERS

router = APIRouter()

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}
TEMP_DIR = os.path.join(tempfile.gettempdir(), "amara")


@router.post("/upload", response_model=UploadResponse, status_code=201)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    tts_provider: str | None = Form(default=None),
    tts_voice: str | None = Form(default=None),
    db: Session = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(400, "Filename is required")

    # Validate file extension
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"Unsupported file type: {ext}. Allowed: {', '.join(ALLOWED_EXTENSIONS)}")

    # Validate file size
    contents = await file.read()
    max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
    if len(contents) > max_bytes:
        raise HTTPException(413, f"File too large. Max: {settings.MAX_FILE_SIZE_MB}MB")

    # Validate TTS provider
    provider_name = tts_provider or settings.TTS_PROVIDER
    if provider_name not in PROVIDERS:
        raise HTTPException(400, f"Unknown TTS provider: {provider_name}. Available: {list(PROVIDERS.keys())}")
    # Only use env TTS_VOICE if provider matches env TTS_PROVIDER and user didn't specify
    if tts_voice:
        voice = tts_voice
    elif not tts_provider or tts_provider == settings.TTS_PROVIDER:
        voice = settings.TTS_VOICE
    else:
        voice = None  # Let the provider use its own default

    # Save temp file
    Path(TEMP_DIR).mkdir(parents=True, exist_ok=True)
    temp_path = os.path.join(TEMP_DIR, f"upload_{file.filename}")
    with open(temp_path, "wb") as f:
        f.write(contents)

    # Create DB record
    job = Conversion(
        original_filename=file.filename,
        file_type=ext.lstrip("."),
        status="queued",
        tts_provider=provider_name,
        tts_voice=voice,
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    # Kick off background conversion
    background_tasks.add_task(
        run_conversion,
        job_id=job.id,
        file_path=temp_path,
        file_extension=ext,
        tts_provider=provider_name,
        tts_voice=voice,
        db=db,
    )

    return UploadResponse(job_id=job.id, filename=file.filename, status="queued")
