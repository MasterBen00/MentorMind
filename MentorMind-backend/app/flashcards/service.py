from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.generation import StructuredGenerationService
from app.flashcards.models import Flashcard
from app.topics.models import LearningTopic
from app.users.models import User


class FlashcardService:
    def __init__(self, db: Session) -> None:
        self.db = db

    async def generate(self, user: User, topic_id: UUID, count: int) -> list[Flashcard]:
        topic = self._topic_for_user(user, topic_id)
        existing = list(self.db.scalars(select(Flashcard).where(Flashcard.user_id == user.id, Flashcard.topic_id == topic.id)))
        if existing:
            return existing
        nodes = sorted(topic.nodes, key=lambda node: node.sort_order)[:count]
        concepts = [node.title for node in nodes]
        generated = await StructuredGenerationService().flashcards(topic.title, concepts, count)
        cards = [
            Flashcard(
                user_id=user.id,
                topic_id=topic.id,
                question=card.question,
                answer=card.answer,
            )
            for card in generated.flashcards
        ]
        self.db.add_all(cards)
        self.db.commit()
        return list(self.db.scalars(select(Flashcard).where(Flashcard.user_id == user.id, Flashcard.topic_id == topic.id)))

    def review(self, user: User, card_id: UUID, remembered: bool) -> Flashcard:
        card = self.db.get(Flashcard, card_id)
        if card is None or card.user_id != user.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Flashcard not found")
        previous_successes = round(card.success_rate * card.review_count)
        card.review_count += 1
        successes = previous_successes + (1 if remembered else 0)
        card.success_rate = round(successes / card.review_count, 2)
        self.db.commit()
        self.db.refresh(card)
        return card

    def _topic_for_user(self, user: User, topic_id: UUID) -> LearningTopic:
        topic = self.db.get(LearningTopic, topic_id)
        if topic is None or topic.user_id != user.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")
        return topic
