from uuid import UUID

from pydantic import BaseModel, Field


class FlashcardRead(BaseModel):
    id: UUID
    topic_id: UUID
    question: str
    answer: str
    review_count: int
    success_rate: float

    model_config = {"from_attributes": True}


class FlashcardReviewRequest(BaseModel):
    remembered: bool


class FlashcardGenerateRequest(BaseModel):
    count: int = Field(default=5, ge=1, le=20)

