# MentorMind

MentorMind is an AI learning coach that builds learning roadmaps, generates lessons, quizzes, flashcards, study plans, resource recommendations, and memory-aware tutor answers. It also supports RAG over pasted notes and uploaded learning files.

The app is intentionally built like a production-style full-stack project: FastAPI backend, Vue 3 frontend, SQLAlchemy/Alembic persistence, PostgreSQL with PGVector-ready storage, Ollama-backed AI with fallback behavior, Resend-ready passwordless auth, tests, Docker, and deployment docs.

## Screenshots

The left sidebar is the main navigation surface. These screenshots show every sidebar destination in the app.

### Dashboard

The dashboard shows learner metrics, topic creation, topic progress, and the selected topic's knowledge map.

![MentorMind dashboard](docs/assets/mentormind-sidepanel-dashboard.png)

### Workspace

The workspace generates the main study artifacts for a selected topic: lessons, Mermaid diagrams, quizzes, flashcards, and study plans.

![MentorMind workspace](docs/assets/mentormind-sidepanel-workspace.png)

### Tutor

The tutor answers memory-aware questions and can return visual Mermaid explanations.

![MentorMind tutor](docs/assets/mentormind-sidepanel-tutor.png)

### Resources

The resources view ranks recommended learning material and tracks each learner's resource status.

![MentorMind resources](docs/assets/mentormind-sidepanel-resources.png)

### RAG

The RAG view ingests notes and uploaded documents, retrieves relevant chunks, and summarizes learner memory into strengths, weak areas, and next recommendations.

![MentorMind RAG](docs/assets/mentormind-sidepanel-rag.png)

## Core Capabilities

| Area | Implemented |
| --- | --- |
| Auth | Passwordless magic links, local auto-verification, JWT bearer sessions, stored active-token hashes. |
| Learning | Topics, generated roadmaps, knowledge nodes, progress updates, dashboard metrics, study streak tracking. |
| AI | Ollama structured generation, deterministic fallback, LangGraph workflow routing, persisted agent runs. |
| Study tools | Lessons, rendered Mermaid diagrams, quizzes, flashcards, study plans, tutor chat. |
| RAG and memory | PDF/DOCX/TXT/Markdown/raw-text ingestion, chunking, embeddings, PGVector-ready storage, memory summaries. |
| Resources | Ranked recommendations plus adapters for YouTube, GitHub, Google Books, Coursera, Udemy, Pluralsight, and O'Reilly. |
| Operations | Request metrics, latency headers, process-local rate limiting, background job tracking, Docker Compose, Alembic startup migrations. |
| Tests | FastAPI integration tests, frontend build/type checks, unit tests, and Playwright E2E workflow coverage. |

## Architecture

```text
MentorMind
|-- MentorMind-backend
|   |-- app/main.py                 FastAPI app factory, middleware, router registration
|   |-- app/api/v1/router.py        HTTP endpoints
|   |-- app/auth                    Magic links, JWT sessions, auth dependencies
|   |-- app/topics                  Topics, roadmaps, dashboard progress
|   |-- app/ai                      Ollama, structured generation, LangGraph
|   |-- app/rag                     Extraction, chunking, embeddings, retrieval
|   |-- app/resources               External learning-provider adapters
|   |-- app/memory                  Learner memory summaries
|   |-- app/jobs                    Background job records
|   |-- app/observability           Metrics and rate-limit middleware
|   |-- app/db                      SQLAlchemy engine, sessions, model registry
|   |-- alembic                     Database migrations
|   `-- tests                       Backend integration tests
|-- MentorMind-Web
|   |-- src/views/HomeView.vue      Main learning dashboard
|   |-- src/stores/learning.ts      Pinia store and API client
|   `-- src/components              Mermaid rendering and UI components
|-- docs                            Architecture, API, runbook, learning guides
`-- docker-compose.yml              PostgreSQL/PGVector, backend, frontend
```

Runtime flow:

```text
Vue UI
  -> FastAPI /api/v1 endpoint
  -> Pydantic validation
  -> auth and database dependencies
  -> service layer
  -> SQLAlchemy, Ollama, Resend, or provider adapter
  -> typed JSON response
  -> Pinia store updates the dashboard
```

## Quick Start With Docker

Run the full stack:

```powershell
cd C:\Users\maste\Desktop\Projects\MentorMind
docker compose up --build
```

Services:

- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`
- PostgreSQL/PGVector: `localhost:5432`

The backend container runs Alembic before starting Uvicorn:

```shell
alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Manual Local Development

Use this flow when you want backend and frontend logs in separate terminals.

### 1. Start PostgreSQL

```powershell
cd C:\Users\maste\Desktop\Projects\MentorMind
docker compose up -d postgres
```

### 2. Start The Backend

```powershell
cd C:\Users\maste\Desktop\Projects\MentorMind\MentorMind-backend
Copy-Item .env.example .env
python -m pip install uv
python -m uv sync
python -m uv run alembic upgrade head
python -m uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend URLs:

- `http://127.0.0.1:8000/health`
- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/redoc`
- `http://127.0.0.1:8000/api/v1`

### 3. Start The Frontend

```powershell
cd C:\Users\maste\Desktop\Projects\MentorMind\MentorMind-Web
Copy-Item .env.example .env
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

Open:

```text
http://127.0.0.1:5173
```

Local auth behavior:

- With `APP_ENV=local`, magic-link login auto-verifies through the development response.
- Use `learner@example.com` for quick local testing.
- In production, configure Resend and use a verified sender/domain.

### 4. Optional Local AI

The app still works without Ollama because deterministic fallback generation is implemented. For real local model output:

```powershell
ollama pull llama3.1
ollama pull embeddinggemma
```

Confirm Ollama is reachable at:

```text
http://localhost:11434
```

## Configuration

Backend configuration lives in `MentorMind-backend/.env`. Start from `MentorMind-backend/.env.example`.

| Variable | Purpose |
| --- | --- |
| `APP_ENV` | Use `local` for development magic-link auto-verification. |
| `DATABASE_URL` | SQLAlchemy database URL. PostgreSQL with PGVector is recommended. |
| `JWT_SECRET_KEY` | Secret used to sign access tokens. Replace in production. |
| `FRONTEND_URL` | Frontend URL used in auth redirects. |
| `CORS_ORIGINS` | JSON list of browser origins allowed to call the API. |
| `RESEND_API_KEY` | Enables real magic-link email delivery. |
| `AUTH_FROM_EMAIL` | Sender used for auth emails. |
| `OLLAMA_BASE_URL` | Ollama server URL. |
| `OLLAMA_MODEL` | Generation model. |
| `OLLAMA_EMBEDDING_MODEL` | Embedding model. |
| `EMBEDDING_DIMENSIONS` | Embedding vector size expected by storage. |

Frontend configuration lives in `MentorMind-Web/.env`:

| Variable | Purpose |
| --- | --- |
| `VITE_API_BASE_URL` | FastAPI base URL, usually `http://localhost:8000/api/v1` locally. |

## Verify

Backend:

```powershell
cd C:\Users\maste\Desktop\Projects\MentorMind\MentorMind-backend
python -m uv run pytest
```

Frontend:

```powershell
cd C:\Users\maste\Desktop\Projects\MentorMind\MentorMind-Web
npm run build
npm run test:unit -- --run
npm run test:e2e -- --project=chromium
```

Manual smoke test:

1. Open `http://127.0.0.1:5173`.
2. Sign in with `learner@example.com`.
3. Create a topic.
4. Generate a lesson, quiz, flashcards, and study plan.
5. Ask the tutor a visual question.
6. Save a note in RAG.
7. Summarize memory.

## Deployment Checklist

1. Provision PostgreSQL with PGVector support.
2. Build and deploy the backend container.
3. Set production backend environment variables.
4. Replace `JWT_SECRET_KEY` with a strong secret.
5. Run `alembic upgrade head` during backend startup or release.
6. Configure Resend with a verified sender/domain.
7. Set `RESEND_API_KEY` and `AUTH_FROM_EMAIL`.
8. Deploy Ollama or point `OLLAMA_BASE_URL` to a reachable model host.
9. Pull `OLLAMA_MODEL` and `OLLAMA_EMBEDDING_MODEL`.
10. Build the frontend with production `VITE_API_BASE_URL`.
11. Deploy `MentorMind-Web/dist` to static hosting or a CDN.
12. Set `FRONTEND_URL` and `CORS_ORIGINS` to the deployed frontend origin.
13. Verify `/health`, `/docs`, magic-link login, topic creation, RAG upload, and AI generation.

Production notes:

- Do not use `APP_ENV=local` in production.
- Restrict `CORS_ORIGINS` to trusted frontend URLs.
- Enable database backups and platform log collection.
- Monitor request latency, API errors, database errors, and Ollama latency.
- Move long-running extraction/model work to durable workers if production load grows.

## Documentation

- [Project Overview](docs/PROJECT_OVERVIEW.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [API Reference](docs/API_REFERENCE.md)
- [AI Workflows](docs/AI_WORKFLOWS.md)
- [Runbook](docs/RUNBOOK.md)
- [FastAPI Learning Guide](docs/FASTAPI_LEARNING_GUIDE.md)
- [Implementation Status](docs/IMPLEMENTATION_STATUS.md)
- [Next Steps](docs/NEXT_STEPS.md)
- [Decisions](docs/DECISIONS.md)
- [Development Log](docs/DEVELOPMENT_LOG.md)
