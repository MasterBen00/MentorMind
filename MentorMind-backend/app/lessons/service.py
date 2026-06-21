from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.ai.generation import StructuredGenerationService
from app.lessons.models import Lesson
from app.memory.models import LearningMemory
from app.topics.models import KnowledgeNode, LearningTopic
from app.users.models import User


class LessonService:
    def __init__(self, db: Session) -> None:
        self.db = db

    async def generate(self, user: User, topic_id: UUID, concept: str | None, visual_mode: bool) -> Lesson:
        topic = self.db.get(LearningTopic, topic_id)
        if topic is None or topic.user_id != user.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")
        node = self._current_node(topic)
        title = concept or node.title if node else topic.title
        generated = await StructuredGenerationService().lesson(topic.title, title, visual_mode)
        lesson = Lesson(
            topic_id=topic.id,
            title=generated.title,
            content_markdown=generated.content_markdown,
            diagram_mermaid=generated.diagram_mermaid,
            status="ready",
        )
        self.db.add(lesson)
        self.db.add(
            LearningMemory(
                user_id=user.id,
                topic_id=topic.id,
                memory_type="lesson_generated",
                content=f"Generated lesson for {topic.title} / {title}",
                strength="neutral",
            )
        )
        self.db.commit()
        self.db.refresh(lesson)
        return lesson

    def _current_node(self, topic: LearningTopic) -> KnowledgeNode | None:
        return next((node for node in sorted(topic.nodes, key=lambda item: item.sort_order) if node.status != "completed"), None)
