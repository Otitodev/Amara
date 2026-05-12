# AGENTS.md

Project Amara — document-to-audiobook web app. Upload documents (PDF, DOCX, TXT, MD) → extract text → format script → generate TTS audio → serve MP3.

## Architecture

```
React frontend (:5173) → FastAPI backend (:8000) → PostgreSQL
                                    ├── TTS provider (openai | edge | gtts | elevenlabs)
                                    └── local disk (backend/audio_files/)
```

## Development commands

```bash
# Backend (Windows: venv\Scripts\activate, else: venv/bin/activate)
cd backend
python -m venv venv
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev        # vite dev server
npm run build      # production build
npm run lint       # eslint

# Tests (backend only, uses unittest)
cd backend
python -m unittest discover tests
python -m unittest tests.test_formatter

# Lint / format (backend)
cd backend
ruff check .
ruff format .
```

## Processing pipeline

`upload → extracting → formatting → generating → done` (or `failed`)

1. **Extract** text by file extension (pdfplumber, python-docx, raw read)
2. **Format script** via formatter (`faithful` or `audiobook` mode):
   - If `OPENAI_API_KEY` is set: uses OpenAI LLM formatting
   - Otherwise: local regex cleanup (`CleanupScriptFormatter`)
   - Formatter failure falls back to raw text with `formatting_status=fallback`
3. **Generate** audio via configured TTS provider, chunking + ffmpeg concat
4. **Copy** to `backend/audio_files/{job_id}.mp3` (local disk, not R2)
5. **Duration** extracted via `ffprobe`

## Key facts

- **ffmpeg and ffprobe must be on PATH** — required at runtime for audio stitching and duration
- **Edge TTS is the default** and works without any API key
- **Config** in `backend/config.py` looks for `.env` in `backend/` first, then project root. All settings have defaults except API keys
- **Migrations** run automatically on startup from `backend/migrations/*.sql` files (applied in alphabetical order, tracked in `schema_migrations` table)
- **Audio storage** is local disk at `AUDIO_DIR` (defaults to `backend/audio_files/`). There is no R2/boto3 integration despite what older docs may say
- **API endpoints**: `POST /api/upload`, `GET /api/jobs`, `GET /api/jobs/{id}`, `DELETE /api/jobs/{id}`, `GET /api/audio/{id}`
- **Job statuses**: `queued`, `extracting`, `formatting`, `generating`, `done`, `failed`
- **Script modes**: `faithful` (clean text, preserve structure) and `audiobook` (rewrite for natural spoken flow)
- **No auth**, single-user MVP
- Frontend polls `/api/jobs/{id}` every 5 seconds (see `components/JobStatus.jsx`)
- **Max file size**: 20 MB (configurable via `MAX_FILE_SIZE_MB`)
- Frontend API base URL defaults to `http://localhost:8000/api`, overridable via `VITE_API_BASE` env var (see `src/api.js`)
- PDF extraction falls back to Tesseract OCR if pdfplumber finds no text
