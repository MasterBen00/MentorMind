from uuid import UUID

from pydantic import BaseModel, Field


class QuizQuestion(BaseModel):
    id: str
    question_type: str
    prompt: str
    choices: list[str] = []
    answer: str
    explanation: str
    concept: str


class QuizRead(BaseModel):
    topic_id: UUID
    questions: list[QuizQuestion]


class QuizAnswer(BaseModel):
    question_id: str
    answer: str


class QuizSubmitRequest(BaseModel):
    answers: list[QuizAnswer] = Field(min_length=1)


class QuizAttemptRead(BaseModel):
    id: UUID
    topic_id: UUID
    score: float
    total_questions: int
    mistakes_json: str

    model_config = {"from_attributes": True}

