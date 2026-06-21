# Next Steps

## Highest Priority

1. Validate production Resend delivery with a verified domain.
2. Validate Ollama generation and embedding models on the deployment host.
3. Validate PostgreSQL/PGVector vector writes and similarity search at deployment scale.
4. Replace search-link provider adapters with authenticated provider API clients where API keys are available.
5. Move background jobs to a distributed worker when deployment needs multi-instance processing.
6. Add production dashboards and alerting around `/api/v1/metrics`.

## Technical Debt

- RAG uses direct PGVector ordering on PostgreSQL and local cosine fallback elsewhere; result quality still depends on embedding model quality.
- Background jobs currently use FastAPI background tasks, not a distributed queue.
- Provider adapters are search-link adapters until API credentials and terms are configured.
- AI generation falls back deterministically when Ollama is unreachable.

## Future Improvements

- Add authenticated provider integrations for YouTube, GitHub, Google Books, Coursera, Udemy, Pluralsight, and O'Reilly.
- Add spaced repetition scheduling for flashcards.
- Add evaluation tests for AI agent outputs.
