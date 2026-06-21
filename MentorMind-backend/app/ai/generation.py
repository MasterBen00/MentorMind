from pydantic import BaseModel, Field

from app.ai.providers import AIMessage, AIProvider
from app.ai.service import get_ai_provider


class GeneratedLesson(BaseModel):
    title: str
    content_markdown: str
    diagram_mermaid: str | None = None


class GeneratedQuizQuestion(BaseModel):
    id: str
    question_type: str = "multiple_choice"
    prompt: str
    choices: list[str] = Field(default_factory=list)
    answer: str
    explanation: str
    concept: str


class GeneratedQuiz(BaseModel):
    questions: list[GeneratedQuizQuestion]


class GeneratedFlashcard(BaseModel):
    question: str
    answer: str
    concept: str
    difficulty: str = "medium"


class GeneratedFlashcards(BaseModel):
    flashcards: list[GeneratedFlashcard]


class GeneratedMilestone(BaseModel):
    day: int
    focus: str
    deliverable: str


class GeneratedStudyPlan(BaseModel):
    title: str
    milestones: list[GeneratedMilestone]


class StructuredGenerationService:
    def __init__(self, provider: AIProvider | None = None) -> None:
        self.provider = provider or get_ai_provider()

    async def lesson(self, topic: str, concept: str, visual_mode: bool) -> GeneratedLesson:
        fallback = GeneratedLesson(
            title=f"{topic}: {concept}",
            content_markdown=(
                f"## {concept}\n\n"
                f"In {topic}, this concept matters because it connects the learner's current foundation to practical usage.\n\n"
                "### Mental Model\n"
                "Start with the smallest working idea, then connect it to the surrounding system. Focus on inputs, outputs, responsibilities, and failure modes.\n\n"
                "### Worked Example\n"
                f"Imagine you are explaining {concept} to a teammate. Define the role it plays, show one normal flow, then name one common mistake.\n\n"
                "### Practice\n"
                "Write a three-sentence explanation, draw the flow from memory, and answer one quiz question before moving on."
            ),
            diagram_mermaid=(
                "flowchart LR\n"
                f"  A[\"Prior knowledge: {topic} basics\"] --> B[\"Concept: {concept}\"]\n"
                "  B --> C[\"Example\"]\n"
                "  B --> D[\"Common mistake\"]\n"
                "  C --> E[\"Practice question\"]\n"
                "  D --> E\n"
                if visual_mode
                else None
            ),
        )
        return await self._structured(
            GeneratedLesson,
            "Generate a concise adaptive lesson. Return only JSON matching the schema.",
            f"Topic: {topic}\nConcept: {concept}\nVisual mode: {visual_mode}",
            fallback,
        )

    async def quiz(self, topic: str, concepts: list[str]) -> GeneratedQuiz:
        fallback = GeneratedQuiz(
            questions=[
                GeneratedQuizQuestion(
                    id=f"q{index + 1}",
                    prompt=f"Which statement best describes {concept} in {topic}?",
                    choices=[
                        f"{concept} is a core part of {topic}.",
                        f"{concept} is unrelated to {topic}.",
                        f"{concept} only matters after production deployment.",
                        f"{concept} replaces all other concepts.",
                    ],
                    answer=f"{concept} is a core part of {topic}.",
                    explanation=f"{concept} is part of the roadmap and should connect to examples and practice.",
                    concept=concept,
                )
                for index, concept in enumerate(concepts[:5])
            ]
        )
        return await self._structured(
            GeneratedQuiz,
            "Generate assessment questions. Return only JSON matching the schema.",
            f"Topic: {topic}\nConcepts: {', '.join(concepts)}",
            fallback,
        )

    async def flashcards(self, topic: str, concepts: list[str], count: int) -> GeneratedFlashcards:
        fallback = GeneratedFlashcards(
            flashcards=[
                GeneratedFlashcard(
                    question=f"What is the role of {concept} in {topic}?",
                    answer=f"{concept} is a key concept in {topic}; explain its responsibility, inputs, outputs, and one common pitfall.",
                    concept=concept,
                )
                for concept in concepts[:count]
            ]
        )
        return await self._structured(
            GeneratedFlashcards,
            "Generate concise flashcards for review. Return only JSON matching the schema.",
            f"Topic: {topic}\nConcepts: {', '.join(concepts[:count])}",
            fallback,
        )

    async def study_plan(self, topic: str, concepts: list[str], duration_days: int) -> GeneratedStudyPlan:
        fallback = GeneratedStudyPlan(
            title=f"{topic} in {duration_days} days",
            milestones=[
                GeneratedMilestone(
                    day=min(index + 1, duration_days),
                    focus=concept,
                    deliverable=f"Explain {concept}, answer a quiz, and create one example.",
                )
                for index, concept in enumerate(concepts)
            ],
        )
        return await self._structured(
            GeneratedStudyPlan,
            "Generate a practical study plan. Return only JSON matching the schema.",
            f"Topic: {topic}\nDuration days: {duration_days}\nConcepts: {', '.join(concepts)}",
            fallback,
        )

    async def _structured[T: BaseModel](self, schema: type[T], system: str, user: str, fallback: T) -> T:
        try:
            result = await self.provider.generate_structured(
                [AIMessage(role="system", content=system), AIMessage(role="user", content=user)],
                schema,
            )
            return result if isinstance(result, schema) else schema.model_validate(result)
        except Exception:
            return fallback
