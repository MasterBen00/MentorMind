# API Reference

Base path: `/api/v1`

## System

- `GET /health`: service health check.
- `GET /api/v1/metrics`: in-memory request count, error count, and average latency.
- `GET /api/v1/integrations/validate`: authenticated Resend/Ollama/database readiness check.

## Auth

- `POST /auth/magic-link`
  - Body: `{ "email": "learner@example.com" }`
  - Creates or finds a user and sends a magic login link.
  - In local development, returns `dev_magic_link`.

- `POST /auth/verify`
  - Body: `{ "token": "..." }`
  - Consumes a magic-link token and returns a bearer JWT plus user profile.

## Users

- `GET /me`
  - Requires bearer token.
  - Returns current user.

## Topics

- `POST /topics`
  - Requires bearer token.
  - Body: `{ "title": "Kafka", "goal": "Learn Kafka in 2 weeks", "target_deadline_days": 14 }`
  - Creates a learning topic and initial roadmap nodes.

- `GET /topics`
  - Requires bearer token.
  - Lists the current user's topics.

- `GET /topics/{topic_id}`
  - Requires bearer token.
  - Returns one topic if owned by the current user.

- `PATCH /topics/{topic_id}/nodes/{node_id}`
  - Requires bearer token.
  - Body: `{ "status": "completed", "mastery_level": 0.85 }`
  - Updates roadmap progress and recalculates topic completion.

## Dashboard

- `GET /dashboard`
  - Requires bearer token.
  - Returns active topic count, average completion, streak placeholder, weak areas, strengths, recommended next lesson, and topics.

## Lessons

- `POST /topics/{topic_id}/lessons/generate`
  - Requires bearer token.
  - Body: `{ "concept": "Partitions", "visual_mode": true }`
  - Generates and stores a lesson with optional Mermaid diagram.

## Resources

- `GET /topics/{topic_id}/resources`
  - Requires bearer token.
  - Generates or returns ranked learning resources for the topic.

- `PATCH /resources/{resource_id}`
  - Requires bearer token.
  - Body: `{ "status": "bookmarked" }`
  - Tracks resource state: `recommended`, `viewed`, `completed`, `bookmarked`, or `favorite`.

## Providers

- `GET /providers/search?query=Kafka`
  - Requires bearer token.
  - Returns adapter results for YouTube, GitHub, Google Books, Coursera, Udemy, Pluralsight, and O'Reilly.

## Quizzes

- `GET /topics/{topic_id}/quizzes/generate`
  - Requires bearer token.
  - Generates deterministic assessment questions from the topic roadmap.

- `POST /topics/{topic_id}/quizzes/attempts`
  - Requires bearer token.
  - Body: `{ "answers": [{ "question_id": "q1", "answer": "..." }] }`
  - Stores score and mistakes, and records weak concepts in learning memory.

## Flashcards

- `POST /topics/{topic_id}/flashcards/generate`
  - Requires bearer token.
  - Body: `{ "count": 5 }`
  - Generates flashcards from roadmap nodes.

- `PATCH /flashcards/{card_id}/review`
  - Requires bearer token.
  - Body: `{ "remembered": true }`
  - Updates review count and success rate.

## Study Plans

- `POST /topics/{topic_id}/study-plans`
  - Requires bearer token.
  - Body: `{ "duration_days": 14 }`
  - Generates milestone JSON from the topic roadmap.

## RAG

- `POST /rag/documents`
  - Requires bearer token.
  - Body: `{ "filename": "notes.txt", "content_type": "text/plain", "text": "..." }`
  - Chunks and stores learner material.

- `POST /rag/upload`
  - Requires bearer token.
  - Multipart field: `file`
  - Supports PDF, DOCX, TXT, and Markdown. Extracted text is chunked and embedded.

- `POST /rag/upload/jobs`
  - Requires bearer token.
  - Multipart field: `file`
  - Creates a background upload job and returns job status metadata.

- `POST /rag/search`
  - Requires bearer token.
  - Body: `{ "query": "partitions" }`
  - Returns embedding-ranked chunks with keyword boost. PostgreSQL deployments also store PGVector-compatible vectors.

## Memory

- `GET /memory/summary`
  - Requires bearer token.
  - Returns strengths, weak areas, recent activity, and next recommendations from learner memory.

## Jobs

- `GET /jobs/{job_id}`
  - Requires bearer token.
  - Returns background job status, result, or error.

## Tutor

- `POST /tutor/chat`
  - Requires bearer token.
  - Body: `{ "topic_id": "...", "message": "Explain partitions", "visual_mode": true }`
  - Returns a memory-aware tutor answer, optional Mermaid diagram, and next actions.

## AI

- `POST /ai/learning-workflow`
  - Requires bearer token.
  - Body: `{ "topic": "Kafka", "learner_context": "Weak on partitions" }`
  - Runs the LangGraph learning workflow through teacher, quiz, flashcard, planner, and progress nodes.

- `POST /ai/complete`
  - Requires bearer token.
  - Body: `{ "system": "You are MentorMind", "prompt": "Explain Kafka partitions" }`
  - Calls Ollama when available and falls back to deterministic output when local Ollama is unavailable.
