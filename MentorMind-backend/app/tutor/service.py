from sqlalchemy import select
from sqlalchemy.orm import Session

from app.memory.models import LearningMemory
from app.topics.models import LearningTopic
from app.tutor.schemas import TutorChatResponse
from app.users.models import User


class TutorService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def chat(self, user: User, topic: LearningTopic, message: str, visual_mode: bool) -> TutorChatResponse:
        memories = list(
            self.db.scalars(
                select(LearningMemory)
                .where(LearningMemory.user_id == user.id, LearningMemory.topic_id == topic.id)
                .order_by(LearningMemory.created_at.desc())
                .limit(5)
            )
        )
        weak = [memory.content for memory in memories if memory.strength == "weak"]
        context = f"I remember {len(memories)} recent learning events for you."
        if weak:
            context += f" Weak areas to revisit: {', '.join(weak[:3])}."
        answer = (
            f"{context}\n\n"
            f"For {topic.title}, here is a coach-style answer to: {message}\n\n"
            "1. Start from the concept's responsibility.\n"
            "2. Connect it to something you already studied.\n"
            "3. Test yourself with one small example before moving on."
        )
        diagram = None
        if visual_mode:
            diagram = (
                "flowchart TD\n"
                "  A[\"Question\"] --> B[\"Known concepts\"]\n"
                "  B --> C[\"Target explanation\"]\n"
                "  C --> D[\"Practice\"]\n"
                "  D --> E[\"Memory update\"]\n"
            )
        self.db.add(
            LearningMemory(
                user_id=user.id,
                topic_id=topic.id,
                memory_type="user_question",
                content=message,
                strength="neutral",
            )
        )
        self.db.commit()
        return TutorChatResponse(
            answer=answer,
            diagram_mermaid=diagram,
            next_actions=["Generate a quiz", "Create flashcards", "Mark the next roadmap node complete"],
        )

