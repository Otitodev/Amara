# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Project Amara is a document-to-audiobook web application. Users upload documents (PDF, DOCX, TXT, MD), which are converted to MP3 audio via a swappable TTS provider (OpenAI, Edge TTS, gTTS, or ElevenLabs). Processing is asynchronous — the frontend polls for job status.

## Architecture

```
React Frontend (port 5173)
    │ HTTP REST
    ▼
FastAPI Backend (port 8000)
    ├──► PostgreSQL — job metadata (conversions table)
    ├──► TTS Provider — swappable: OpenAI TTS, Edge TTS, gTTS, or ElevenLabs
    └──► Cloudflare R2 — audio file storage (via boto3 S3-compatible client)
```

**Processing pipeline** (`services/pipeline.py`): upload → extract text → chunk text → call selected TTS provider per chunk → stitch MP3 segments with pydub → upload to R2 → update DB status.

**TTS provider architecture** (`services/tts/`): strategy pattern via `BaseTTSProvider`. Each provider implements `generate_chunk()`, `max_chunk_size()`, `default_voice()`, and `available_voices()`. The base class handles chunking and stitching. Factory: `get_tts_provider(name)`. MVP providers: `openai`, `edge`, `gtts`, `elevenlabs`.

**Job statuses:** `queued` → `extracting` → `generating` → `done` / `failed`

## Development Commands

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev
```

## API Endpoints

- `POST /api/upload` — upload document, returns job_id (multipart/form-data, optional `tts_provider` and `tts_voice` fields)
- `GET /api/jobs/{job_id}` — poll job status, returns presigned audio URL when done
- `GET /api/jobs` — list all conversions (history)
- `DELETE /api/jobs/{job_id}` — delete job and its R2 audio file

## Key Design Decisions

- **Text extraction** uses a strategy pattern: `get_extractor(extension)` returns the appropriate `BaseExtractor` subclass (PDF via pdfplumber, DOCX via python-docx, TXT/MD read directly). PDF falls back to Tesseract OCR if no text found.
- **Background processing** uses FastAPI `BackgroundTasks` for MVP (no Celery/Redis).
- **R2 access** uses presigned URLs with 1-hour expiry for audio playback/download.
- **Audio stitching** via `ffmpeg concat` demuxer (subprocess) — chunks are concatenated then temp files cleaned up. Note: pydub is not used because its `audioop` dependency was removed in Python 3.13+.
- **Audio duration** extracted via `ffprobe` (subprocess), not pydub, for the same reason.
- **Audio storage** is local disk (`backend/audio_files/`) for MVP — served via `GET /api/audio/{job_id}`. The TRD specifies Cloudflare R2 for production; the interface in `services/storage.py` is designed for easy swap to boto3/presigned URLs later.
- Frontend polls `/api/jobs/{id}` every 5 seconds until terminal state.

## Environment Variables

Required in `.env`: `OPENAI_API_KEY`, `ELEVENLABS_API_KEY`, `R2_ENDPOINT_URL`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET_NAME`, `DATABASE_URL`, `TTS_PROVIDER` (openai/edge/gtts/elevenlabs), `TTS_VOICE`, `MAX_FILE_SIZE_MB`

## Constraints

- Max file size: 20MB, ~200 pages
- Single-user MVP (no auth beyond basic session)
- No real-time streaming — async generation + polling
- English only for TTS
- ffmpeg must be installed locally for pydub audio stitching
