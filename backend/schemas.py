from datetime import datetime

from pydantic import BaseModel


class UploadResponse(BaseModel):
    job_id: str
    filename: str
    status: str
    script_mode: str


class JobResponse(BaseModel):
    job_id: str
    filename: str
    status: str
    tts_provider: str
    tts_voice: str | None
    script_mode: str
    formatting_status: str | None = None
    formatting_error_message: str | None = None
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
    script_mode: str
    formatting_status: str | None = None
    audio_duration_seconds: int | None = None
    created_at: datetime
