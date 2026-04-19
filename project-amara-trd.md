# Project Amara — Technical Requirements Document (TRD)
**Version:** 1.0 MVP  
**Author:** Otito Ogene  
**Date:** April 2026  
**Status:** Draft

---

## 1. System Architecture Overview

```
[React Frontend]
      │
      │ HTTP (REST)
      ▼
[FastAPI Backend]
      │
      ├──► [PostgreSQL] — job metadata, conversion history
      ├──► [TTS Provider] — text to audio (OpenAI / Edge TTS / gTTS)
      └──► [Cloudflare R2] — audio file storage
```

Processing flow:
1. User uploads file via React frontend
2. FastAPI receives file, saves temporarily, kicks off background task
3. Background task: extract text → call configured TTS provider → stitch audio → upload to R2
4. Job status updated at each step in PostgreSQL
5. Frontend polls job status; on completion renders audio player + download link

---

## 2. Project Structure

```
amara/
├── backend/
│   ├── main.py                  # FastAPI app entry point
│   ├── config.py                # Env vars and settings
│   ├── database.py              # DB connection and session
│   ├── models.py                # SQLAlchemy models
│   ├── schemas.py               # Pydantic request/response schemas
│   ├── routers/
│   │   ├── uploads.py           # Upload and job endpoints
│   │   └── jobs.py              # Status and history endpoints
│   ├── services/
│   │   ├── extractor.py         # Text extraction logic
│   │   ├── tts/
│   │   │   ├── __init__.py       # get_tts_provider() factory
│   │   │   ├── base.py           # BaseTTSProvider abstract class
│   │   │   ├── openai_tts.py     # OpenAI TTS provider
│   │   │   ├── edge_tts.py       # Edge TTS provider
│   │   │   └── gtts_provider.py  # gTTS provider
│   │   ├── storage.py           # Cloudflare R2 integration
│   │   └── pipeline.py          # Orchestrates extraction → TTS → storage
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── components/
│   │   │   ├── UploadForm.jsx
│   │   │   ├── JobStatus.jsx
│   │   │   ├── AudioPlayer.jsx
│   │   │   └── ConversionHistory.jsx
│   │   └── api.js               # Axios API client
│   └── package.json
└── .env
```

---

## 3. Database Schema

### Table: `conversions`

| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID (PK) | Auto-generated |
| `original_filename` | VARCHAR(255) | Original uploaded file name |
| `file_type` | VARCHAR(10) | `pdf`, `docx`, `txt`, `md` |
| `status` | VARCHAR(20) | `queued`, `extracting`, `generating`, `done`, `failed` |
| `error_message` | TEXT | Null unless status = `failed` |
| `audio_r2_key` | VARCHAR(500) | R2 object key for audio file |
| `tts_provider` | VARCHAR(20) | Provider used: `openai`, `edge`, `gtts` |
| `tts_voice` | VARCHAR(50) | Voice identifier used for generation |
| `audio_duration_seconds` | INTEGER | Duration of generated audio |
| `created_at` | TIMESTAMP | Auto |
| `updated_at` | TIMESTAMP | Auto, updated on status change |

```sql
CREATE TABLE conversions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    original_filename VARCHAR(255) NOT NULL,
    file_type VARCHAR(10) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'queued',
    error_message TEXT,
    audio_r2_key VARCHAR(500),
    tts_provider VARCHAR(20) NOT NULL DEFAULT 'openai',
    tts_voice VARCHAR(50),
    audio_duration_seconds INTEGER,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

---

## 4. API Endpoints

### POST `/api/upload`
Upload a document and start conversion job.

**Request:** `multipart/form-data`
- `file`: binary file (pdf, docx, txt, md)
- `tts_provider` (optional): `openai`, `edge`, `gtts` — defaults to `TTS_PROVIDER` env var
- `tts_voice` (optional): voice identifier — defaults to `TTS_VOICE` env var

**Response:** `201 Created`
```json
{
  "job_id": "uuid",
  "filename": "document.pdf",
  "status": "queued"
}
```

---

### GET `/api/jobs/{job_id}`
Get status of a specific conversion job.

**Response:** `200 OK`
```json
{
  "job_id": "uuid",
  "filename": "document.pdf",
  "status": "done",
  "audio_url": "https://presigned-r2-url...",
  "audio_duration_seconds": 420,
  "created_at": "2026-04-18T10:00:00Z"
}
```

---

### GET `/api/jobs`
List all conversion jobs (history).

**Response:** `200 OK`
```json
[
  {
    "job_id": "uuid",
    "filename": "document.pdf",
    "status": "done",
    "audio_duration_seconds": 420,
    "created_at": "2026-04-18T10:00:00Z"
  }
]
```

---

### DELETE `/api/jobs/{job_id}`
Delete a job and its associated audio file from R2.

**Response:** `204 No Content`

---

## 5. File Extraction Service

```python
# services/extractor.py

from abc import ABC, abstractmethod
import pdfplumber
from docx import Document

class BaseExtractor(ABC):
    @abstractmethod
    def extract(self, file_path: str) -> str:
        pass

class TextExtractor(BaseExtractor):
    def extract(self, file_path: str) -> str:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

class PDFExtractor(BaseExtractor):
    def extract(self, file_path: str) -> str:
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        if not text.strip():
            # Fallback to OCR
            text = self._ocr_fallback(file_path)
        return text

    def _ocr_fallback(self, file_path: str) -> str:
        import pytesseract
        from pdf2image import convert_from_path
        images = convert_from_path(file_path)
        return "\n".join(pytesseract.image_to_string(img) for img in images)

class DOCXExtractor(BaseExtractor):
    def extract(self, file_path: str) -> str:
        doc = Document(file_path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs)

def get_extractor(file_extension: str) -> BaseExtractor:
    extractors = {
        ".pdf": PDFExtractor,
        ".docx": DOCXExtractor,
        ".txt": TextExtractor,
        ".md": TextExtractor,
    }
    extractor_class = extractors.get(file_extension.lower())
    if not extractor_class:
        raise ValueError(f"Unsupported file type: {file_extension}")
    return extractor_class()
```

---

## 6. TTS Service (Provider Architecture)

The TTS layer uses a strategy pattern. All providers implement `BaseTTSProvider`, and the pipeline selects one via `get_tts_provider(name)`.

```python
# services/tts/base.py

from abc import ABC, abstractmethod
from pathlib import Path

class BaseTTSProvider(ABC):
    """Interface that all TTS providers must implement."""

    @abstractmethod
    def generate_chunk(self, text: str, output_path: str, voice: str) -> str:
        """Convert a single text chunk to an audio file. Returns the output file path."""
        pass

    @abstractmethod
    def max_chunk_size(self) -> int:
        """Max characters per API call for this provider."""
        pass

    @abstractmethod
    def default_voice(self) -> str:
        """Default voice identifier for this provider."""
        pass

    @abstractmethod
    def available_voices(self) -> list[str]:
        """List of supported voice identifiers."""
        pass

    def chunk_text(self, text: str) -> list[str]:
        """Split text into chunks respecting the provider's character limit."""
        chunk_size = self.max_chunk_size()
        words = text.split()
        chunks, current = [], []
        current_len = 0
        for word in words:
            if current_len + len(word) > chunk_size:
                chunks.append(" ".join(current))
                current, current_len = [], 0
            current.append(word)
            current_len += len(word) + 1
        if current:
            chunks.append(" ".join(current))
        return chunks

    def generate_audio(self, text: str, output_path: str, voice: str | None = None) -> str:
        """Full pipeline: chunk → generate per chunk → stitch. Shared across all providers."""
        voice = voice or self.default_voice()
        chunks = self.chunk_text(text)
        audio_segments = []

        for i, chunk in enumerate(chunks):
            segment_path = f"{output_path}_chunk_{i}.mp3"
            self.generate_chunk(chunk, segment_path, voice)
            audio_segments.append(segment_path)

        return self._stitch_audio(audio_segments, output_path)

    def _stitch_audio(self, segments: list[str], output_path: str) -> str:
        from pydub import AudioSegment
        combined = AudioSegment.empty()
        for seg in segments:
            combined += AudioSegment.from_mp3(seg)
        combined.export(output_path, format="mp3")
        for seg in segments:
            Path(seg).unlink(missing_ok=True)
        return output_path
```

```python
# services/tts/openai_tts.py

import openai
from services.tts.base import BaseTTSProvider

class OpenAITTSProvider(BaseTTSProvider):
    def max_chunk_size(self) -> int:
        return 4000

    def default_voice(self) -> str:
        return "nova"

    def available_voices(self) -> list[str]:
        return ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]

    def generate_chunk(self, text: str, output_path: str, voice: str) -> str:
        client = openai.OpenAI()
        response = client.audio.speech.create(model="tts-1", voice=voice, input=text)
        response.stream_to_file(output_path)
        return output_path
```

```python
# services/tts/edge_tts.py

import edge_tts
import asyncio
from services.tts.base import BaseTTSProvider

class EdgeTTSProvider(BaseTTSProvider):
    def max_chunk_size(self) -> int:
        return 5000

    def default_voice(self) -> str:
        return "en-US-AriaNeural"

    def available_voices(self) -> list[str]:
        return [
            "en-US-AriaNeural", "en-US-GuyNeural", "en-US-JennyNeural",
            "en-GB-SoniaNeural", "en-GB-RyanNeural",
        ]

    def generate_chunk(self, text: str, output_path: str, voice: str) -> str:
        communicate = edge_tts.Communicate(text, voice)
        asyncio.run(communicate.save(output_path))
        return output_path
```

```python
# services/tts/gtts_provider.py

from gtts import gTTS
from services.tts.base import BaseTTSProvider

class GTTSProvider(BaseTTSProvider):
    def max_chunk_size(self) -> int:
        return 5000

    def default_voice(self) -> str:
        return "en"  # gTTS uses language codes, not voice names

    def available_voices(self) -> list[str]:
        return ["en", "en-au", "en-uk", "en-us", "en-in"]

    def generate_chunk(self, text: str, output_path: str, voice: str) -> str:
        tts = gTTS(text=text, lang=voice)
        tts.save(output_path)
        return output_path
```

```python
# services/tts/__init__.py

from services.tts.base import BaseTTSProvider
from services.tts.openai_tts import OpenAITTSProvider
from services.tts.edge_tts import EdgeTTSProvider
from services.tts.gtts_provider import GTTSProvider

PROVIDERS = {
    "openai": OpenAITTSProvider,
    "edge": EdgeTTSProvider,
    "gtts": GTTSProvider,
}

def get_tts_provider(name: str = "openai") -> BaseTTSProvider:
    provider_class = PROVIDERS.get(name.lower())
    if not provider_class:
        raise ValueError(f"Unknown TTS provider: {name}. Available: {list(PROVIDERS.keys())}")
    return provider_class()
```

---

## 7. Storage Service (Cloudflare R2)

```python
# services/storage.py

import boto3
from botocore.config import Config
from config import settings

def get_r2_client():
    return boto3.client(
        "s3",
        endpoint_url=settings.R2_ENDPOINT_URL,
        aws_access_key_id=settings.R2_ACCESS_KEY_ID,
        aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
        config=Config(signature_version="s3v4"),
        region_name="auto",
    )

def upload_audio(local_path: str, r2_key: str) -> str:
    client = get_r2_client()
    client.upload_file(local_path, settings.R2_BUCKET_NAME, r2_key)
    return r2_key

def get_presigned_url(r2_key: str, expires_in: int = 3600) -> str:
    client = get_r2_client()
    return client.generate_presigned_url(
        "get_object",
        Params={"Bucket": settings.R2_BUCKET_NAME, "Key": r2_key},
        ExpiresIn=expires_in,
    )

def delete_audio(r2_key: str):
    client = get_r2_client()
    client.delete_object(Bucket=settings.R2_BUCKET_NAME, Key=r2_key)
```

---

## 8. Pipeline Orchestration

```python
# services/pipeline.py

import os
import uuid
from pathlib import Path
from services.extractor import get_extractor
from services.tts import get_tts_provider
from services.storage import upload_audio

TEMP_DIR = "/tmp/amara"

def run_conversion(job_id: str, file_path: str, file_extension: str, db,
                    tts_provider: str = "openai", tts_voice: str | None = None):
    try:
        # Step 1: Extract text
        update_status(db, job_id, "extracting")
        extractor = get_extractor(file_extension)
        text = extractor.extract(file_path)

        # Step 2: Generate audio via selected TTS provider
        update_status(db, job_id, "generating")
        audio_path = os.path.join(TEMP_DIR, f"{job_id}.mp3")
        Path(TEMP_DIR).mkdir(parents=True, exist_ok=True)
        provider = get_tts_provider(tts_provider)
        provider.generate_audio(text, audio_path, voice=tts_voice)

        # Step 3: Upload to R2
        r2_key = f"audio/{job_id}.mp3"
        upload_audio(audio_path, r2_key)

        # Step 4: Update DB
        update_status(db, job_id, "done", audio_r2_key=r2_key)

    except Exception as e:
        update_status(db, job_id, "failed", error_message=str(e))
    finally:
        # Clean up temp files
        Path(file_path).unlink(missing_ok=True)
        Path(audio_path).unlink(missing_ok=True)
```

---

## 9. Environment Variables

```env
# OpenAI
OPENAI_API_KEY=sk-...

# Cloudflare R2
R2_ENDPOINT_URL=https://<account_id>.r2.cloudflarestorage.com
R2_ACCESS_KEY_ID=...
R2_SECRET_ACCESS_KEY=...
R2_BUCKET_NAME=amara-audio

# PostgreSQL
DATABASE_URL=postgresql://user:password@localhost:5432/amara

# App
TTS_PROVIDER=openai          # openai, edge, gtts
TTS_VOICE=nova               # provider-specific voice identifier
MAX_FILE_SIZE_MB=20
```

---

## 10. Python Dependencies

```txt
fastapi
uvicorn
sqlalchemy
psycopg2-binary
pydantic
python-multipart
pdfplumber
python-docx
pytesseract
pdf2image
openai
edge-tts
gTTS
boto3
pydub
python-dotenv
```

---

## 11. Frontend Component Map

| Component | Responsibility |
|-----------|---------------|
| `UploadForm` | Drag-and-drop + file picker, triggers POST /api/upload |
| `JobStatus` | Polls GET /api/jobs/{id} every 5s, shows progress bar |
| `AudioPlayer` | HTML5 audio player + download button using presigned URL |
| `ConversionHistory` | Lists all past jobs from GET /api/jobs, with play/delete actions |

---

## 12. Error Handling Strategy

| Scenario | Handling |
|----------|---------|
| Unsupported file type | Return 400 immediately at upload |
| PDF with no extractable text | Attempt OCR fallback via Tesseract |
| OCR also fails | Mark job as `failed` with clear error message |
| TTS provider API error | Retry once; if still fails, mark job `failed` |
| Unknown TTS provider name | Return 400 immediately at upload |
| R2 upload failure | Mark job `failed`; temp audio cleaned up |
| File too large | Return 413 at upload endpoint |

---

## 13. Local Development Setup

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
createdb amara  # or via psql
uvicorn main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev  # runs on port 5173
```

---

## 14. Future Technical Considerations (v2+)

- Replace `FastAPI BackgroundTasks` with Celery + Redis for concurrent job handling
- Add JWT authentication and per-user data isolation
- Rate limiting on upload endpoint
- Webhook or WebSocket for real-time job status (replace polling)
- CDN in front of R2 for audio delivery
- Managed PostgreSQL (Render / Railway / Neon) when moving to cloud
- CI/CD pipeline (GitHub Actions → Railway or Fly.io)
- Additional TTS providers: ElevenLabs (voice cloning), Google Cloud TTS, Amazon Polly, Piper (fully offline/self-hosted)
