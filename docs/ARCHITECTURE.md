# Architecture

## Backend

The backend is a FastAPI application under `MentorMind-backend/app`.

- `api/`: HTTP routing and request/response schemas.
- `auth/`: passwordless magic-link login, JWT session creation, auth dependencies.
- `users/`: user model and repository.
- `topics/`: learning topics, generated roadmap nodes, dashboard summary.
- `lessons/`, `quizzes/`, `flashcards/`, `memory/`, `rag/`: lesson generation, assessment, review, learner memory, upload extraction, embeddings, and retrieval.
- `resources/`: resource recommendation and consumption tracking.
- `study_plans/`: milestone plan generation.
- `tutor/`: memory-aware tutor chat service.
- `ai/`: Ollama provider, structured generation, completion endpoint, and LangGraph workflows.
- `providers/`: resource-provider adapters for external learning sources.
- `observability/`: request metrics and rate limiting middleware.
- `jobs/`: background job tracking and status APIs.
- `db/`: SQLAlchemy base, session factory, model imports.
- `core/`: configuration.
- `shared/`: cross-cutting utilities.

## Frontend

The frontend is a Vue 3, TypeScript, Vite, Pinia application under `MentorMind-Web`.

- `src/views/HomeView.vue`: current app dashboard.
- `src/stores/learning.ts`: typed Pinia API store for auth, dashboard, generation, RAG, uploads, memory summaries, and progress.
- `src/features/`: reserved feature modules for auth, dashboard, topics, learning, quizzes, flashcards, and settings.

## AI Architecture

Business services depend on `AIProvider`, not directly on Ollama. Generation services request structured JSON from Ollama using JSON schema output and fall back deterministically when Ollama is unavailable. LangGraph workflows support conditional routing and persisted agent runs. Long-running work can be tracked through `background_jobs`; the current implementation uses FastAPI background tasks, with a clean upgrade path to a distributed worker.

## Data Flow

1. User requests a magic link.
2. Backend creates or finds the user and stores a hashed one-time token.
3. User verifies the token and receives a JWT access token.
4. Authenticated users create learning topics.
5. Topic service creates a default roadmap and knowledge nodes.
6. Dashboard service summarizes topics, weak areas, strengths, and recommended next lesson.
7. The learner generates lessons, quizzes, flashcards, resources, plans, notes, and tutor answers from the selected topic.
8. Uploaded documents are extracted, chunked, embedded, and searched through RAG.
9. Quiz mistakes, tutor questions, and progress events are stored as learning memories for future personalization.
10. Study activity rows drive streak calculations.
