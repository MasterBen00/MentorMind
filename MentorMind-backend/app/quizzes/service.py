import json
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.ai.generation import StructuredGenerationService
from app.memory.models import LearningMemory
from app.quizzes.models import QuizAttempt
from app.quizzes.schemas import QuizAnswer, QuizQuestion, QuizRead
from app.topics.models import LearningTopic
from app.users.models import User


class QuizService:
    def __init__(self, db: Session) -> None:
        self.db = db

    async def generate(self, user: User, topic_id: UUID) -> QuizRead:
        topic = self._topic_for_user(user, topic_id)
        concepts = [node.title for node in sorted(topic.nodes, key=lambda node: node.sort_order)][:3] or [topic.title]
        generated = await StructuredGenerationService().quiz(topic.title, concepts)
        questions = [
            QuizQuestion(
                id=question.id,
                question_type=question.question_type,
                prompt=question.prompt,
                choices=question.choices,
                answer=question.answer,
                explanation=question.explanation,
                concept=question.concept,
            )
            for question in generated.questions
        ]
        return QuizRead(topic_id=topic.id, questions=questions)

    async def submit(self, user: User, topic_id: UUID, answers: list[QuizAnswer]) -> QuizAttempt:
        quiz = await self.generate(user, topic_id)
        answer_key = {question.id: question for question in quiz.questions}
        correct = 0
        mistakes: list[dict[str, str]] = []
        for answer in answers:
            question = answer_key.get(answer.question_id)
            if question and answer.answer.strip().lower() == question.answer.strip().lower():
                correct += 1
            elif question:
                mistakes.append({"concept": question.concept, "expected": question.answer, "received": answer.answer})
        score = round(correct / len(answers) * 100, 2)
        attempt = QuizAttempt(
            user_id=user.id,
            topic_id=topic_id,
            question_type="mixed",
            score=score,
            total_questions=len(answers),
            mistakes_json=json.dumps(mistakes),
        )
        self.db.add(attempt)
        for mistake in mistakes:
            self.db.add(
                LearningMemory(
                    user_id=user.id,
                    topic_id=topic_id,
                    memory_type="weak_concept",
                    content=mistake["concept"],
                    strength="weak",
                )
            )
        self.db.commit()
        self.db.refresh(attempt)
        return attempt

    def _topic_for_user(self, user: User, topic_id: UUID) -> LearningTopic:
        topic = self.db.get(LearningTopic, topic_id)
        if topic is None or topic.user_id != user.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")
        return topic
