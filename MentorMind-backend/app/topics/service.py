from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.memory.models import LearningMemory
from app.memory.service import MemoryService
from app.topics.models import KnowledgeNode, LearningTopic
from app.topics.repository import TopicRepository
from app.topics.schemas import DashboardSummary, TopicCreate
from app.users.models import User


DEFAULT_ROADMAPS: dict[str, list[str]] = {
    "kafka": ["Basics", "Topics", "Producers", "Consumers", "Partitions", "Consumer Groups", "Replication"],
    "system design": ["Requirements", "Load Balancing", "Caching", "Databases", "Queues", "Scalability", "Tradeoffs"],
    "docker": ["Images", "Containers", "Volumes", "Networking", "Compose", "Security"],
    "kubernetes": ["Pods", "Deployments", "Services", "Ingress", "Config", "Observability"],
}


class TopicService:
    def __init__(self, db: Session) -> None:
        self.repo = TopicRepository(db)

    def create_topic(self, user: User, payload: TopicCreate) -> LearningTopic:
        topic = LearningTopic(
            user_id=user.id,
            title=payload.title.strip(),
            goal=payload.goal,
            target_deadline_days=payload.target_deadline_days,
        )
        key = payload.title.strip().lower()
        subtopics = DEFAULT_ROADMAPS.get(key, ["Foundations", "Core Concepts", "Worked Examples", "Practice", "Review"])
        nodes = [KnowledgeNode(title=name, sort_order=index) for index, name in enumerate(subtopics)]
        return self.repo.create(topic, nodes)

    def list_topics(self, user: User) -> list[LearningTopic]:
        return self.repo.list_for_user(user.id)

    def get_topic(self, topic_id: UUID, user: User) -> LearningTopic:
        topic = self.repo.get_for_user(topic_id, user.id)
        if topic is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")
        return topic

    def update_node(self, topic_id: UUID, node_id: UUID, user: User, status_value: str, mastery_level: float) -> KnowledgeNode:
        topic = self.get_topic(topic_id, user)
        node = next((item for item in topic.nodes if item.id == node_id), None)
        if node is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Knowledge node not found")
        allowed = {"not_started", "in_progress", "completed", "review"}
        if status_value not in allowed:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Unsupported node status")
        node.status = status_value
        node.mastery_level = max(0.0, min(1.0, mastery_level))
        completed = sum(1 for item in topic.nodes if item.status == "completed")
        topic.completion_percentage = round(completed / len(topic.nodes) * 100, 2) if topic.nodes else 0.0
        topic.mastery_level = round(sum(item.mastery_level for item in topic.nodes) / len(topic.nodes), 2) if topic.nodes else 0.0
        topic.confidence_score = topic.mastery_level
        self.repo.db.add(
            LearningMemory(
                user_id=user.id,
                topic_id=topic.id,
                memory_type="progress_update",
                content=f"{node.title}: {status_value}",
                strength="strong" if node.mastery_level >= 0.75 else "neutral",
            )
        )
        MemoryService(self.repo.db).record_activity(user)
        self.repo.db.commit()
        self.repo.db.refresh(node)
        return node

    def dashboard(self, user: User) -> DashboardSummary:
        topics = self.list_topics(user)
        active_topics = [topic for topic in topics if topic.status == "active"]
        average = sum(topic.completion_percentage for topic in topics) / len(topics) if topics else 0.0
        weak_areas = [node.title for topic in topics for node in topic.nodes if node.mastery_level < 0.4][:5]
        strengths = [node.title for topic in topics for node in topic.nodes if node.mastery_level >= 0.75][:5]
        recommended = None
        for topic in topics:
            next_node = next((node.title for node in sorted(topic.nodes, key=lambda item: item.sort_order) if node.status != "completed"), None)
            if next_node:
                recommended = f"{topic.title}: {next_node}"
                break
        return DashboardSummary(
            active_topics=len(active_topics),
            average_completion=round(average, 2),
            current_streak=MemoryService(self.repo.db).current_streak(user),
            recommended_lesson=recommended,
            weak_areas=weak_areas,
            strengths=strengths,
            topics=topics,
        )
