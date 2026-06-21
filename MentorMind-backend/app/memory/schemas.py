from pydantic import BaseModel, Field


class MemorySummary(BaseModel):
    strengths: list[str] = Field(default_factory=list)
    weak_areas: list[str] = Field(default_factory=list)
    recent_activity: list[str] = Field(default_factory=list)
    next_recommendations: list[str] = Field(default_factory=list)

