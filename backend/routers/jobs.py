from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from database import get_db
from models import Conversion
from schemas import JobListItem, JobResponse
from services.storage import delete_audio, get_audio_path
from services.tts import PROVIDERS

router = APIRouter()


@router.get("/jobs", response_model=list[JobListItem])
def list_jobs(db: Session = Depends(get_db)):
    jobs = db.query(Conversion).order_by(Conversion.created_at.desc()).all()
    return [
        JobListItem(
            job_id=j.id,
            filename=j.original_filename,
            status=j.status,
            tts_provider=j.tts_provider,
            tts_voice=j.tts_voice,
            script_mode=j.script_mode,
            formatting_status=j.formatting_status,
            audio_duration_seconds=j.audio_duration_seconds,
            created_at=j.created_at,
        )
        for j in jobs
    ]


@router.get("/jobs/{job_id}", response_model=JobResponse)
def get_job(job_id: str, db: Session = Depends(get_db)):
    job = db.query(Conversion).filter(Conversion.id == job_id).first()
    if not job:
        raise HTTPException(404, "Job not found")

    audio_url = None
    if job.status == "done" and job.audio_storage_key:
        audio_url = f"/api/audio/{job.id}"

    return JobResponse(
        job_id=job.id,
        filename=job.original_filename,
        status=job.status,
        tts_provider=job.tts_provider,
        tts_voice=job.tts_voice,
        script_mode=job.script_mode,
        formatting_status=job.formatting_status,
        formatting_error_message=job.formatting_error_message,
        error_message=job.error_message,
        audio_url=audio_url,
        audio_duration_seconds=job.audio_duration_seconds,
        created_at=job.created_at,
        updated_at=job.updated_at,
    )


@router.delete("/jobs/{job_id}", status_code=204)
def delete_job(job_id: str, db: Session = Depends(get_db)):
    job = db.query(Conversion).filter(Conversion.id == job_id).first()
    if not job:
        raise HTTPException(404, "Job not found")

    if job.audio_storage_key:
        delete_audio(job.audio_storage_key)

    db.delete(job)
    db.commit()


@router.get("/audio/{job_id}")
def serve_audio(job_id: str, db: Session = Depends(get_db)):
    job = db.query(Conversion).filter(Conversion.id == job_id).first()
    if not job or not job.audio_storage_key:
        raise HTTPException(404, "Audio not found")

    path = get_audio_path(job.audio_storage_key)
    if not path:
        raise HTTPException(404, "Audio file missing")

    return FileResponse(
        path,
        media_type="audio/mpeg",
        filename=f"{job.original_filename}.mp3",
    )


@router.get("/voices")
def list_voices():
    """Return available TTS providers and their voices."""
    result = {}
    for name, provider_cls in PROVIDERS.items():
        try:
            p = provider_cls()
            result[name] = {
                "label": name.capitalize(),
                "voices": p.available_voices(),
                "default_voice": p.default_voice(),
            }
        except Exception:
            result[name] = {
                "label": name.capitalize(),
                "voices": [],
                "default_voice": "",
            }
    return result
