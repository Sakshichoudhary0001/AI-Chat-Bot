# AI Chatbot

A full-stack AI chatbot application built with React, FastAPI, SQLAlchemy, JWT auth, document ingestion, optional OpenAI-backed responses, and a lightweight RAG flow.

## Architecture

- Frontend: React + React Router + Axios
- Backend: FastAPI + SQLAlchemy + JWT auth
- Database: PostgreSQL (docker-compose) and SQLite fallback for local development
- AI layer: context-aware responses and document retrieval via custom embedding store

## Project structure

```text
backend/
  app/
    api/
    core/
    db/
    models/
    schemas/
    services/
  tests/
frontend/
  src/
```

## Quick start

1. Create a Python environment using Python 3.11 or 3.10.
2. Install backend dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
3. Copy the environment file and fill in values:
   ```bash
   cp .env.example .env
   ```
4. Start the backend:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
5. In a second terminal, install and start the frontend:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## Docker

```bash
docker compose up --build
```

## Features implemented

- User signup/login with JWT
- Protected routes and auth state in the React UI
- Chat history and conversation management
- Document upload for TXT/PDF/DOCX
- Simple RAG-style context retrieval from uploaded content
- Admin analytics dashboard

## Notes

The AI layer uses OpenAI when `OPENAI_API_KEY` is configured. Without a key, it falls back to a deterministic local response engine and local document retrieval so the app can still run offline.
