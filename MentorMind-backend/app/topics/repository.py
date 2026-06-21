from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.topics.models import KnowledgeNode, LearningTopic


class TopicRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_for_user(self, user_id: UUID) -> list[LearningTopic]:
        return list(
            self.db.scalars(
                select(LearningTopic)
                .options(selectinload(LearningTopic.nodes))
                .where(LearningTopic.user_id == user_id)
                .order_by(LearningTopic.updated_at.desc())
            )
        )

    def get_for_user(self, topic_id: UUID, user_id: UUID) -> LearningTopic | None:
        return self.db.scalar(
            select(LearningTopic)
            .options(selectinload(LearningTopic.nodes))
            .where(LearningTopic.id == topic_id, LearningTopic.user_id == user_id)
        )

    def create(self, topic: LearningTopic, nodes: list[KnowledgeNode]) -> LearningTopic:
        self.db.add(topic)
        self.db.flush()
        for node in nodes:
            node.topic_id = topic.id
            self.db.add(node)
        self.db.commit()
        self.db.refresh(topic)
        return topic

