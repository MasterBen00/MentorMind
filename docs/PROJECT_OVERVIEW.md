# MentorMind Project Overview

MentorMind is an AI learning coach that helps users learn any topic while preserving long-term learning memory. It is designed to know what a learner has studied, where they are strong, where they struggle, and which lesson should come next.

The product combines passwordless authentication, topic roadmaps, progress tracking, quizzes, flashcards, resource recommendations, visual explanations, RAG over uploaded documents, and LangGraph-based tutor agents.

## Current Phase

Phase 1 is underway. The current implementation establishes the application architecture, authentication foundation, user/topic models, dashboard API, Vue dashboard shell, database schema, and documentation baseline.

## Product Principles

- Persistent learner memory is a first-class domain, not chat history bolted onto prompts.
- AI provider usage is abstracted so Ollama can be replaced or complemented by OpenAI, Anthropic, Gemini, or Azure OpenAI.
- The backend uses clean architecture boundaries: API routes call services, services coordinate repositories and domain models.
- The frontend is feature-based and should prioritize the real learning workspace over marketing pages.

## Learning Documentation

- `docs/FASTAPI_LEARNING_GUIDE.md` is a comprehensive FastAPI guide based on MentorMind's backend implementation. It explains the FastAPI concepts used in this project and the advanced FastAPI features still worth learning.
