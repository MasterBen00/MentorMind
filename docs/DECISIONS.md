# Architectural Decisions

## 2026-06-21: Clean Architecture Backend Structure

Decision: Organize the backend by domain modules with API routes delegating to services and repositories.

Reasoning: MentorMind will grow into AI workflows, RAG, quizzes, and long-term memory. Keeping business logic out of controllers prevents the API layer from becoming the system's core.

## 2026-06-21: Passwordless Auth Only

Decision: Implement email magic-link authentication and JWT bearer sessions. No password tables or social login were added.

Reasoning: This matches the product requirement and keeps account creation low-friction.

## 2026-06-21: HMAC Magic-Link Token Storage

Decision: Store one-time magic-link tokens as HMAC-SHA256 hashes using the server secret.

Reasoning: Magic-link tokens are high-entropy random values, not human passwords. HMAC hashing avoids storing bearer tokens in plaintext and avoids password-hashing limits that do not apply to random tokens.

## 2026-06-21: AI Provider Abstraction

Decision: Define an `AIProvider` interface and an `OllamaProvider` implementation boundary.

Reasoning: The initial provider is Ollama, but the product explicitly needs future OpenAI, Anthropic, Gemini, and Azure OpenAI support.

## 2026-06-21: SQLite Local Default, PostgreSQL Migration Ready

Decision: Use SQLite as the default local `DATABASE_URL` while providing Alembic schema support for PostgreSQL.

Reasoning: This keeps the project runnable immediately while leaving the production database direction intact.

## 2026-06-21: Feature-Based Frontend

Decision: Use feature folders and a dashboard-first app shell.

Reasoning: MentorMind is a tool, not a landing page. The first screen should be the learning workspace.

## 2026-06-21: Deterministic Fallbacks Behind LLM Generators

Decision: Use Ollama structured outputs for generation while preserving deterministic fallbacks.

Reasoning: This keeps tests and local development reliable even when Ollama is unavailable, while production can use local model outputs through the same service API.

## 2026-06-21: Ollama Fallback Behavior

Decision: The Ollama provider attempts `/api/generate` and falls back to deterministic text when the local model service is unavailable.

Reasoning: The app should remain runnable for development and tests even when Ollama is not running, while still using Ollama immediately when available.

## 2026-06-21: Keyword RAG Before PGVector

Decision: Store embedding JSON for all environments and PGVector columns for PostgreSQL deployments.

Reasoning: SQLite tests and local development remain simple, while production PostgreSQL can use PGVector indexes and vector similarity operations.

## 2026-06-21: Resend REST Instead Of SDK

Decision: Use Resend's HTTPS REST API directly for magic-link email delivery.

Reasoning: The auth module stays small, avoids SDK-specific coupling, and matches the existing `httpx` dependency.

## 2026-06-21: In-App Rate Limiting And Metrics

Decision: Add lightweight process-local rate limiting and metrics middleware.

Reasoning: This protects local and single-instance deployments immediately. Multi-instance production can replace or supplement it with gateway-level controls.

## 2026-06-21: Search-Link Provider Adapters First

Decision: Implement external provider adapters as stable search-link adapters before authenticated API clients.

Reasoning: The app gains provider coverage immediately without requiring user-owned API keys or violating unknown provider terms. Each adapter has a narrow replacement point for future authenticated clients.
