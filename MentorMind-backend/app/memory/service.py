from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.providers import AIMessage
from app.ai.service import get_ai_provider
from app.memory.activity import StudyActivity
from app.memory.models import LearningMemory
from app.memory.schemas import MemorySummary
from app.shared.time import utc_now
from app.users.models import User


class MemoryService:
    def __init__(self, db: Session) -> None:
        self.db = db

    async def summarize(self, user: User) -> MemorySummary:
        memories = list(
            self.db.scalars(
                select(LearningMemory)
                .where(LearningMemory.user_id == user.id)
                .order_by(LearningMemory.created_at.desc())
                .limit(40)
            )
        )
        fallback = MemorySummary(
            strengths=[memory.content for memory in memories if memory.strength == "strong"][:5],
            weak_areas=[memory.content for memory in memories if memory.strength == "weak"][:5],
            recent_activity=[memory.content for memory in memories[:8]],
            next_recommendations=["Review weak concepts", "Generate a quiz", "Complete the next roadmap node"],
        )
        if not memories:
            return fallback
        try:
            result = await get_ai_provider().generate_structured(
                [
                    AIMessage(role="system", content="Summarize learner memory. Return only JSON matching the schema."),
                    AIMessage(
                        role="user",
                        content="\n".join(f"{memory.memory_type}:{memory.strength}:{memory.content}" for memory in memories),
                    ),
                ],
                MemorySummary,
            )
            return result if isinstance(result, MemorySummary) else MemorySummary.model_validate(result)
        except Exception:
            return fallback

    def record_activity(self, user: User) -> None:
        today = utc_now().date()
        existing = self.db.scalar(
            select(StudyActivity).where(StudyActivity.user_id == user.id, StudyActivity.activity_date == today)
        )
        if existing is None:
            self.db.add(StudyActivity(user_id=user.id, activity_date=today))

    def current_streak(self, user: User) -> int:
        activities = set(self.db.scalars(select(StudyActivity.activity_date).where(StudyActivity.user_id == user.id)))
        streak = 0
        day = utc_now().date()
        while day in activities:
            streak += 1
            day -= timedelta(days=1)
        return streak
