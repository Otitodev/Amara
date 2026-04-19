# Project Amara — Product Requirements Document (PRD)
**Version:** 1.0 MVP  
**Author:** Otito Ogene  
**Date:** April 2026  
**Status:** Draft

---

## 1. Overview

Project Amara is a personal document-to-audiobook web application. It allows a user to upload text-based documents and receive a generated audio file they can listen to at their own pace — while running, commuting, or reading along visually. The goal is a lean, functional MVP built for personal use, with architecture that supports future multi-user scaling.

---

## 2. Problem Statement

Reading large volumes of written content (PDFs, Word docs, research notes) is time-consuming and cognitively demanding. Audio consumption allows for multi-tasking and improves comprehension and retention for auditory learners. No existing free tool handles this end-to-end cleanly for personal, offline-ready use.

---

## 3. Goals

- Upload a document (PDF, DOCX, TXT, MD) and receive a downloadable audio file
- Audio is generated asynchronously — user does not need to wait at screen
- Audio file is stored and retrievable at any time after generation
- Lean stack with minimal third-party dependencies
- Personal use first; architecture supports multi-user in v2

---

## 4. Non-Goals (MVP)

- No real-time audio streaming
- No mobile app (web app only for MVP)
- No OCR for scanned PDFs (fallback exists via Tesseract but not primary flow)
- No user authentication beyond basic session/token (single user)
- No multi-language TTS support
- No text summarisation before TTS (raw document text is converted as-is)

---

## 5. Target User (MVP)

**Primary:** Otito Ogene — auditory learner, processes 5–50 page documents regularly, wants to listen to content while doing other tasks.

**Future:** Knowledge workers, students, researchers who prefer audio consumption of written material.

---

## 6. User Stories

| ID | As a user, I want to… | So that… |
|----|----------------------|----------|
| US-01 | Upload a PDF, DOCX, or TXT file | I can convert any document I have |
| US-02 | See the status of my conversion job | I know whether it's processing, done, or failed |
| US-03 | Download or play the generated audio file | I can listen on any device |
| US-04 | View a list of all my past conversions | I can re-access audio I've already generated |
| US-05 | Delete a conversion and its audio file | I can manage my storage |
| US-06 | Choose which TTS provider and voice to use for a conversion | I can pick the best quality/cost trade-off for each document |

---

## 7. Functional Requirements

### 7.1 File Upload
- Supported formats: `.pdf`, `.docx`, `.txt`, `.md`
- Max file size: 20MB (MVP)
- Max pages: ~200 pages equivalent
- Upload via drag-and-drop or file picker

### 7.2 Text Extraction
- PDF: extract text via pdfplumber; fallback to Tesseract OCR if no extractable text found
- DOCX: extract text via python-docx (paragraphs + tables)
- TXT / MD: read directly as plain text
- Extracted text is cleaned (strip excess whitespace, empty lines)

### 7.3 Audio Generation
- TTS provider is swappable; the system supports multiple providers behind a common interface
- **Supported providers (MVP):**
  - **OpenAI TTS** — `tts-1` model, voices: `alloy`, `echo`, `fable`, `onyx`, `nova`, `shimmer`. Paid API, high quality.
  - **Edge TTS** — Microsoft Edge free TTS API via `edge-tts` package. No API key required. Many voices available.
  - **gTTS** — Google Translate TTS. Free, no API key. Fewer voice options, lower quality.
- Default provider and voice are configurable via environment variables (`TTS_PROVIDER`, `TTS_VOICE`)
- User can optionally select provider and voice per upload via the frontend
- Output format: `.mp3`
- Long documents split into chunks per provider's character/token limits, then audio segments are concatenated
- Adding a new provider requires implementing the `BaseTTSProvider` interface — no changes to the pipeline

### 7.4 Storage
- Generated audio stored in Cloudflare R2
- Uploaded source files stored temporarily; deleted after text extraction
- Audio files retained indefinitely until user deletes them

### 7.5 Job Status Tracking
- Jobs have statuses: `queued` → `extracting` → `generating` → `done` / `failed`
- Frontend polls status endpoint every 5 seconds until terminal state
- On failure, error message is stored and shown to user

### 7.6 Audio Access
- User can stream audio directly in browser (HTML5 audio player)
- User can download the `.mp3` file
- Presigned R2 URL used for access (time-limited)

### 7.7 Conversion History
- List view of all past conversions: filename, date, status, duration, actions
- Actions: play, download, delete

---

## 8. Non-Functional Requirements

- Response time for upload + job queuing: < 3 seconds
- Audio generation time: proportional to document length; acceptable up to 5 minutes for 50-page doc
- The app should work on Chrome, Firefox, Safari (desktop)
- All credentials and API keys stored in environment variables, never hardcoded

---

## 9. Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI (Python) |
| Frontend | React (plain, no heavy UI framework) |
| Database | PostgreSQL (local for MVP, managed cloud later) |
| Object Storage | Cloudflare R2 |
| TTS API | Swappable: OpenAI TTS (default), Edge TTS, gTTS |
| PDF Extraction | pdfplumber |
| DOCX Extraction | python-docx |
| OCR Fallback | Tesseract (pytesseract) |
| Background Jobs | FastAPI BackgroundTasks (MVP); Celery + Redis (v2) |
| Audio Stitching | pydub / ffmpeg |

---

## 10. MVP Milestones

| Milestone | Deliverable |
|-----------|-------------|
| M1 | File upload + text extraction working locally |
| M2 | TTS integration — generate audio from extracted text |
| M3 | R2 storage integration — upload and retrieve audio |
| M4 | Postgres job tracking — status polling working |
| M5 | React frontend — upload, status, history, playback |
| M6 | End-to-end test with real documents |

---

## 11. Future Considerations (v2+)

- Multi-user support with authentication (JWT)
- Subscription or per-upload billing
- File size/page limits per plan
- Summarisation before TTS (optional toggle)
- Mobile app (React Native)
- Batch upload support
- OCR as primary flow for scanned documents
- Additional TTS providers: ElevenLabs (voice cloning), Google Cloud TTS, Amazon Polly, Piper (fully offline)
- Podcast-style chapter markers based on document sections
