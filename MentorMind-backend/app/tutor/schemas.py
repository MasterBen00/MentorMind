from uuid import UUID

from pydantic import BaseModel, Field


class TutorChatRequest(BaseModel):
    topic_id: UUID
    message: str = Field(min_length=1)
    visual_mode: bool = False


class TutorChatResponse(BaseModel):
    answer: str
    diagram_mermaid: str | None = None
    next_actions: list[str]

