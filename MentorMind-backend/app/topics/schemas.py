from uuid import UUID

from pydantic import BaseModel, Field


class TopicCreate(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    goal: str | None = None
    target_deadline_days: int | None = Field(default=None, ge=1, le=365)


class KnowledgeNodeRead(BaseModel):
    id: UUID
    parent_id: UUID | None
    title: str
    status: str
    mastery_level: float
    sort_order: int

    model_config = {"from_attributes": True}


class KnowledgeNodeUpdate(BaseModel):
    status: str
    mastery_level: float


class TopicRead(BaseModel):
    id: UUID
    title: str
    goal: str | None
    status: str
    mastery_level: float
    confidence_score: float
    completion_percentage: float
    nodes: list[KnowledgeNodeRead] = []

    model_config = {"from_attributes": True}


class DashboardSummary(BaseModel):
    active_topics: int
    average_completion: float
    current_streak: int
    recommended_lesson: str | None
    weak_areas: list[str]
    strengths: list[str]
    topics: list[TopicRead]
