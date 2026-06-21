# Features

## Implemented

- Passwordless auth API foundation with one-time hashed magic-link tokens.
- JWT bearer sessions.
- User persistence.
- Learning topic creation.
- Default roadmap generation for common topics.
- Knowledge node persistence.
- Dashboard summary API.
- AI provider abstraction with Ollama boundary.
- Vue dashboard with topics, metrics, knowledge map, and resource recommendations.
- Lesson generation endpoint with Mermaid diagrams.
- Ranked resource recommendation and status tracking.
- Quiz generation and attempt scoring.
- Flashcard generation and review tracking.
- Study plan generation.
- Text-based RAG ingestion and keyword search.
- Memory-aware tutor chat endpoint with visual mode.
- Roadmap node progress updates with completion recalculation.
- LangGraph learning workflow endpoint with teacher, quiz, flashcard, planner, and progress nodes.
- Ollama completion endpoint with deterministic fallback.
- Frontend API integration for auth, dashboard, topics, lessons, quizzes, flashcards, study plans, resources, RAG notes, and tutor chat.
- Structured Ollama generation for lessons, quizzes, flashcards, and study plans.
- Real Resend REST email delivery when configured.
- PDF, DOCX, TXT, and Markdown upload extraction.
- Embedding generation with Ollama fallback and PGVector-ready storage.
- LLM-backed memory summaries.
- Conditional LangGraph routing and persisted agent runs.
- Rendered Mermaid diagrams in the frontend.
- Upload status feedback.
- External provider search adapters.
- Request metrics, latency headers, and rate limiting.
- Background job tracking and upload job endpoint.
- Access-token session persistence.
- Study streak tracking.
- Playwright E2E workflow test.

## Designed, Not Yet Implemented

- Authenticated external provider API clients.
- Distributed job worker process.
- Production alerting dashboards.
