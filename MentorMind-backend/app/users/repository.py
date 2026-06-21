from sqlalchemy import select
from sqlalchemy.orm import Session

from app.users.models import User


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email.lower()))

    def get_or_create_by_email(self, email: str) -> User:
        normalized = email.lower()
        user = self.get_by_email(normalized)
        if user:
            return user
        user = User(email=normalized)
        self.db.add(user)
        self.db.flush()
        return user

