# Database Schema

The initial schema is captured in Alembic revision `20260621_0001_initial_schema.py`.

## Tables

- `users`: learner identity, email, display name, preferred learning style.
- `magic_link_tokens`: hashed one-time login tokens with expiry and consumption timestamp.
- `learning_topics`: user-owned topics with status, mastery, confidence, and completion.
- `knowledge_nodes`: roadmap or knowledge-map nodes for each topic.
- `lessons`: generated lesson content and optional Mermaid diagrams.
- `quiz_attempts`: quiz scores, question type, total questions, and mistakes payload.
- `flashcards`: generated flashcards with review count and success rate.
- `learning_memories`: durable learning facts, weak concepts, strong concepts, and user interactions.
- `uploaded_documents`: RAG document metadata.
- `document_chunks`: extracted document chunks, portable embedding JSON, and PostgreSQL PGVector column via migration.
- `learning_resources`: ranked resources with provider, type, quality rank, recommendation reason, and learner status.
- `study_plans`: generated milestone plans for a topic and duration.
- `agent_runs`: persisted LangGraph workflow inputs and outputs.
- `access_token_sessions`: JWT `jti` sessions for revocation-ready token validation.
- `study_activities`: one row per learner study day for streak calculation.
- `background_jobs`: job status, input, result, and error metadata.

## Future Changes

- Add HNSW/IVFFlat tuning once production PGVector data volume is known.
- Normalize quiz questions and answers if reusable quiz banks become a product requirement.
- Add normalized study plan day rows if milestone analytics need SQL-level querying.
- Add tutor conversation thread tables if full chat transcript history is required beyond memory entries.
