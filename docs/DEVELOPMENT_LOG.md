# Development Log

## 2026-06-21

Feature: Phase 1 foundation.

Files changed:

- `MentorMind-backend/main.py`
- `MentorMind-backend/app/**`
- `MentorMind-backend/alembic/**`
- `MentorMind-backend/tests/test_auth_topics.py`
- `MentorMind-backend/pyproject.toml`
- `MentorMind-Web/src/**`
- `docker-compose.yml`
- `MentorMind-backend/Dockerfile`
- `MentorMind-Web/Dockerfile`
- `docs/**`

Reasoning:

The project began as starter FastAPI and Vue scaffolds. The first implementation pass created the domain boundaries, database model foundation, authentication flow, topic and dashboard APIs, a dashboard-first UI, and documentation required for session continuity.

Verification update:

Backend token hashing was changed from password hashing to HMAC-SHA256 because magic-link tokens are random high-entropy values and can exceed password-hashing input limits.

Infrastructure update:

Docker Compose now defines PostgreSQL with PGVector, the FastAPI backend, and the Vite frontend for local system runs.

Verification:

- `python -m uv run pytest` passed for the backend after refreshing `uv.lock`.
- `npm run build` passed for the frontend.
- `npm run test:unit -- --run` passed for the frontend.
- `python -m alembic upgrade head` created the local development SQLite schema.

Feature: Full workflow expansion.

Files changed:

- `MentorMind-backend/app/resources/**`
- `MentorMind-backend/app/study_plans/**`
- `MentorMind-backend/app/tutor/**`
- `MentorMind-backend/app/lessons/**`
- `MentorMind-backend/app/quizzes/**`
- `MentorMind-backend/app/flashcards/**`
- `MentorMind-backend/app/rag/**`
- `MentorMind-backend/app/api/v1/router.py`
- `MentorMind-backend/app/ai/workflows.py`
- `MentorMind-backend/app/ai/schemas.py`
- `MentorMind-backend/alembic/versions/20260621_0002_resources_study_plans.py`
- `MentorMind-backend/tests/test_auth_topics.py`
- `MentorMind-Web/src/stores/learning.ts`
- `MentorMind-Web/src/views/HomeView.vue`
- `MentorMind-Web/src/assets/main.css`
- `docs/**`

Reasoning:

The user clarified that MentorMind should continue toward the full product. This pass added API-backed workflows for lessons, resources, quizzes, flashcards, study plans, RAG notes, and tutor chat. Generation is deterministic for production testability until Ollama and LangGraph are wired in.

Follow-up:

Added roadmap progress updates and a LangGraph learning workflow endpoint so the architecture now has both learner-state mutation and agent orchestration boundaries.

Browser verification fix:

Added `http://127.0.0.1:5173` to local CORS origins after the in-app browser exposed a failed frontend-to-backend request.

Browser verification:

Confirmed the local UI can sign in through the development magic-link flow, create a Kafka topic, generate a lesson, quiz, flashcards, study plan, tutor answer, save and retrieve a RAG note, bookmark a resource, and mark the next knowledge node complete.

AI provider update:

Upgraded `OllamaProvider` to call local Ollama `/api/generate` with a deterministic fallback and exposed `/api/v1/ai/complete`.

Feature: Phase 2 hardening completion.

Files changed:

- `README.md`
- `docs/RUNBOOK.md`
- `docs/assets/mentormind-dashboard.png`
- `MentorMind-backend/app/ai/**`
- `MentorMind-backend/app/auth/email.py`
- `MentorMind-backend/app/rag/**`
- `MentorMind-backend/app/memory/**`
- `MentorMind-backend/alembic/versions/20260621_0003_embeddings_pgvector.py`
- `MentorMind-backend/alembic/versions/20260621_0004_agent_runs.py`
- `MentorMind-backend/Dockerfile`
- `MentorMind-Web/src/**`

Reasoning:

Implemented structured Ollama outputs with fallback, real Resend REST delivery, PDF/DOCX/TXT/Markdown extraction, embeddings and PGVector-ready storage, memory summaries, conditional persisted LangGraph runs, automatic container migrations, and detailed local/deployment documentation.

Feature: Final hardening sweep.

Files changed:

- `MentorMind-backend/app/observability/**`
- `MentorMind-backend/app/jobs/**`
- `MentorMind-backend/app/providers/**`
- `MentorMind-backend/app/auth/**`
- `MentorMind-backend/app/memory/**`
- `MentorMind-backend/app/rag/service.py`
- `MentorMind-backend/alembic/versions/20260621_0005_sessions_jobs_activity.py`
- `MentorMind-Web/src/components/MermaidDiagram.vue`
- `MentorMind-Web/e2e/learning-flow.spec.ts`
- `docs/**`

Reasoning:

Closed the remaining requested items by adding provider adapters, process-local observability and rate limiting, background job tracking, session validation by JWT ID, study streak activity rows, PGVector SQL search on PostgreSQL, rendered Mermaid diagrams, richer upload status, and a full Playwright workflow test.

Feature: FastAPI learning documentation.

Files changed:

- `docs/FASTAPI_LEARNING_GUIDE.md`
- `README.md`
- `docs/PROJECT_OVERVIEW.md`

Reasoning:

Added a comprehensive FastAPI learning guide for the user, explaining every major FastAPI concept used in MentorMind and additional FastAPI features not yet used in this project.

Feature: Beginner-first FastAPI guide expansion.

Files changed:

- `docs/FASTAPI_LEARNING_GUIDE.md`

Reasoning:

Rewrote the FastAPI guide as a from-scratch curriculum for a beginner, adding HTTP/API fundamentals, a smallest-app walkthrough, detailed explanations of path/query/body parameters, Pydantic schemas, dependency injection, auth, SQLAlchemy sessions, file uploads, background tasks, testing, OpenAPI docs, production concerns, MentorMind route walkthroughs, unused FastAPI features to learn next, and hands-on exercises.

Feature: Sidebar screenshot README expansion.

Files changed:

- `README.md`
- `docs/assets/mentormind-sidepanel-dashboard.png`
- `docs/assets/mentormind-sidepanel-workspace.png`
- `docs/assets/mentormind-sidepanel-tutor.png`
- `docs/assets/mentormind-sidepanel-resources.png`
- `docs/assets/mentormind-sidepanel-rag.png`
- `MentorMind-Web/src/views/HomeView.vue`

Reasoning:

Added one README screenshot for every sidebar destination and updated the sidebar active state so Dashboard, Workspace, Tutor, Resources, and RAG highlight correctly as learners jump between sections.

Feature: README editorial cleanup.

Files changed:

- `README.md`

Reasoning:

Reviewed the README for redundancy and clarity, removed duplicate product-tour screenshots and repeated explanations, grouped capabilities into a compact table, made Docker the fastest path, separated manual development steps, and tightened deployment, verification, and configuration guidance.
