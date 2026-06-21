from uuid import UUID

from pydantic import BaseModel


class LessonCreateRequest(BaseModel):
    concept: str | None = None
    visual_mode: bool = True


class LessonRead(BaseModel):
    id: UUID
    topic_id: UUID
    title: str
    content_markdown: str
    diagram_mermaid: str | None
    status: str

    model_config = {"from_attributes": True}

