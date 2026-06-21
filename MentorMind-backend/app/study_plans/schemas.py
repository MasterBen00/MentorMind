from uuid import UUID

from pydantic import BaseModel, Field


class StudyPlanCreate(BaseModel):
    duration_days: int = Field(default=14, ge=1, le=365)


class StudyPlanRead(BaseModel):
    id: UUID
    topic_id: UUID
    title: str
    duration_days: int
    milestones_json: str

    model_config = {"from_attributes": True}

