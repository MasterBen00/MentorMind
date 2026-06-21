# AI Workflows

## Provider Boundary

All AI workflows should depend on `AIProvider`. Provider-specific APIs belong behind adapters such as `OllamaProvider`.

## LangGraph Agents

- Teacher Agent: explanations, examples, diagrams, and adaptive remediation.
- Quiz Agent: quiz generation, grading rubrics, mistake analysis.
- Flashcard Agent: question/answer generation and review metadata.
- Planner Agent: roadmaps, daily study plans, milestones.
- Progress Agent: strengths, weaknesses, confidence, and next recommendations.

## Memory Context Assembly

Future tutor calls should include:

- Current topic and roadmap node.
- Completed lessons.
- Quiz attempts and mistakes.
- Weak and strong concepts.
- Learning style preference.
- Consumed, completed, bookmarked, and favorite resources.
- Relevant RAG snippets.

## Current Implementation

- Lesson, quiz, flashcard, and study plan generation request structured JSON from Ollama and use deterministic fallbacks when Ollama is unavailable.
- Lesson generation stores a lesson and a memory event.
- Quiz attempts store score and weak concepts as memory records.
- Tutor chat retrieves recent topic memories and adapts the response with weak-area context.
- RAG ingestion extracts PDF/DOCX/TXT/Markdown content, chunks text, generates embeddings, and ranks chunks with cosine similarity plus keyword boost.
- Resource recommendations are ranked and persisted so status can be tracked.
- The `/ai/learning-workflow` endpoint runs a persisted LangGraph workflow with conditional routing through teacher, tool-context, quiz, flashcard, planner, and progress nodes.
- Provider adapters expose YouTube, GitHub, Google Books, Coursera, Udemy, Pluralsight, and O'Reilly search surfaces.

## Current LangGraph Topology

```mermaid
flowchart LR
  Teacher --> Router{"Mode?"}
  Router --> ToolContext
  Router --> Quiz
  Router --> Progress
  ToolContext --> Quiz
  ToolContext --> Planner
  Quiz --> Flashcards
  Flashcards --> Planner
  Planner --> Progress
```

## Visual Learning

The tutor should generate Mermaid diagrams when the learner asks for visual explanations or when a concept is naturally structural, temporal, or relational.
