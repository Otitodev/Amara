import uuid
from datetime import UTC, datetime

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Conversion(Base):
    __tablename__ = "conversions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(10), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="queued")
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    audio_storage_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    tts_provider: Mapped[str] = mapped_column(String(20), nullable=False, default="edge")
    tts_voice: Mapped[str | None] = mapped_column(String(50), nullable=True)
    script_mode: Mapped[str] = mapped_column(String(20), nullable=False, default="audiobook")
    formatted_script: Mapped[str | None] = mapped_column(Text, nullable=True)
    formatting_status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")
    formatting_error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    audio_duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(UTC)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )
