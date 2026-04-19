from datetime import datetime

from pydantic import BaseModel


class UploadResponse(BaseModel):
    job_id: str
    filename: str
    status: str


class JobResponse(BaseModel):
    job_id: str
    filename: str
    status: str
    tts_provider: str
    tts_voice: str | None
    error_message: str | None = None
    audio_url: str | None = None
    audio_duration_seconds: int | None = None
    created_at: datetime
    updated_at: datetime


class JobListItem(BaseModel):
    job_id: str
    filename: str
    status: str
    tts_provider: str
    tts_voice: str | None
    audio_duration_seconds: int | None = None
    created_at: datetime
