import json
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.ai.generation import StructuredGenerationService
from app.study_plans.models import StudyPlan
from app.topics.models import LearningTopic
from app.users.models import User


class StudyPlanService:
    def __init__(self, db: Session) -> None:
        self.db = db

    async def create(self, user: User, topic_id: UUID, duration_days: int) -> StudyPlan:
        topic = self.db.get(LearningTopic, topic_id)
        if topic is None or topic.user_id != user.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")
        nodes = [node.title for node in sorted(topic.nodes, key=lambda item: item.sort_order)] or [topic.title]
        generated = await StructuredGenerationService().study_plan(topic.title, nodes, duration_days)
        plan = StudyPlan(
            user_id=user.id,
            topic_id=topic.id,
            title=generated.title,
            duration_days=duration_days,
            milestones_json=json.dumps([milestone.model_dump() for milestone in generated.milestones]),
        )
        self.db.add(plan)
        self.db.commit()
        self.db.refresh(plan)
        return plan
