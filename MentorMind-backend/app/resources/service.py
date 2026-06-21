from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.resources.models import LearningResource
from app.topics.models import LearningTopic
from app.users.models import User


RESOURCE_LIBRARY: dict[str, list[dict[str, object]]] = {
    "kafka": [
        {
            "title": "Apache Kafka Documentation",
            "url": "https://kafka.apache.org/documentation/",
            "provider": "Apache",
            "resource_type": "documentation",
            "quality_rank": 1,
            "reason": "Canonical reference for broker, producer, consumer, and topic semantics.",
        },
        {
            "title": "Confluent Kafka Fundamentals",
            "url": "https://developer.confluent.io/learn-kafka/",
            "provider": "Confluent",
            "resource_type": "interactive",
            "quality_rank": 2,
            "reason": "Strong conceptual path with visual explanations and guided examples.",
        },
        {
            "title": "Kafka in Action",
            "url": "https://www.manning.com/books/kafka-in-action",
            "provider": "Manning",
            "resource_type": "book",
            "quality_rank": 3,
            "reason": "Useful once the learner is ready for production patterns and tradeoffs.",
        },
    ],
    "system design": [
        {
            "title": "System Design Primer",
            "url": "https://github.com/donnemartin/system-design-primer",
            "provider": "GitHub",
            "resource_type": "repository",
            "quality_rank": 1,
            "reason": "Broad coverage of common architecture patterns with concise diagrams.",
        },
        {
            "title": "Google SRE Book",
            "url": "https://sre.google/sre-book/table-of-contents/",
            "provider": "Google",
            "resource_type": "book",
            "quality_rank": 2,
            "reason": "Excellent for reliability, capacity, and operational tradeoffs.",
        },
    ],
}

DEFAULT_RESOURCES = [
    {
        "title": "Official Documentation",
        "url": "https://devdocs.io/",
        "provider": "Official docs",
        "resource_type": "documentation",
        "quality_rank": 1,
        "reason": "Start with the source of truth and build vocabulary before branching out.",
    },
    {
        "title": "Curated Practice Repository",
        "url": "https://github.com/topics/learning",
        "provider": "GitHub",
        "resource_type": "repository",
        "quality_rank": 2,
        "reason": "Practice examples help convert explanations into durable skill.",
    },
]


class ResourceService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def recommendations(self, user: User, topic_id: UUID) -> list[LearningResource]:
        topic = self._topic_for_user(user, topic_id)
        existing = list(
            self.db.scalars(
                select(LearningResource)
                .where(LearningResource.user_id == user.id, LearningResource.topic_id == topic.id)
                .order_by(LearningResource.quality_rank)
            )
        )
        if existing:
            return existing

        seeds = RESOURCE_LIBRARY.get(topic.title.lower(), DEFAULT_RESOURCES)
        resources = [
            LearningResource(user_id=user.id, topic_id=topic.id, **seed)
            for seed in seeds
        ]
        self.db.add_all(resources)
        self.db.commit()
        return self.recommendations(user, topic_id)

    def update_status(self, user: User, resource_id: UUID, status_value: str) -> LearningResource:
        resource = self.db.get(LearningResource, resource_id)
        if resource is None or resource.user_id != user.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")
        resource.status = status_value
        self.db.commit()
        self.db.refresh(resource)
        return resource

    def _topic_for_user(self, user: User, topic_id: UUID) -> LearningTopic:
        topic = self.db.get(LearningTopic, topic_id)
        if topic is None or topic.user_id != user.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")
        return topic

