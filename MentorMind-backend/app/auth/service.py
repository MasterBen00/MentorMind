from datetime import timedelta
from secrets import token_urlsafe
from uuid import UUID

import jwt
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.email import EmailSender
from app.auth.models import AccessTokenSession, MagicLinkToken
from app.core.config import settings
from app.shared.security import create_token_with_claims, hash_token, verify_token_hash
from app.shared.time import utc_now
from app.users.models import User
from app.users.repository import UserRepository


class AuthService:
    def __init__(self, db: Session, email_sender: EmailSender | None = None) -> None:
        self.db = db
        self.users = UserRepository(db)
        self.email_sender = email_sender or EmailSender()

    async def request_magic_link(self, email: str) -> str | None:
        user = self.users.get_or_create_by_email(email)
        raw_token = token_urlsafe(32)
        magic_token = MagicLinkToken(
            user_id=user.id,
            token_hash=hash_token(raw_token),
            expires_at=utc_now() + timedelta(minutes=settings.magic_link_minutes),
        )
        self.db.add(magic_token)
        self.db.commit()
        link = f"{settings.frontend_url}/auth/verify?token={raw_token}"
        await self.email_sender.send_magic_link(user.email, link)
        return link if settings.app_env == "local" else None

    def verify_magic_link(self, raw_token: str) -> tuple[User, str]:
        tokens = self.db.scalars(
            select(MagicLinkToken)
            .where(MagicLinkToken.consumed_at.is_(None))
            .where(MagicLinkToken.expires_at > utc_now())
            .order_by(MagicLinkToken.created_at.desc())
        ).all()
        matched = next((token for token in tokens if verify_token_hash(raw_token, token.token_hash)), None)
        if matched is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired magic link")
        matched.consumed_at = utc_now()
        user = self.db.get(User, matched.user_id)
        if user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User no longer exists")
        access_token, claims = create_token_with_claims(str(user.id))
        self.db.add(
            AccessTokenSession(
                user_id=user.id,
                jti=str(claims["jti"]),
                expires_at=claims["exp"],
            )
        )
        self.db.commit()
        return user, access_token

    def authenticate_bearer(self, token: str) -> User:
        try:
            payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        except jwt.PyJWTError as exc:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid access token") from exc
        raw_user_id = payload.get("sub")
        jti = payload.get("jti")
        user_id = UUID(str(raw_user_id))
        session = self.db.scalar(
            select(AccessTokenSession)
            .where(AccessTokenSession.jti == str(jti))
            .where(AccessTokenSession.revoked_at.is_(None))
            .where(AccessTokenSession.expires_at > utc_now())
        )
        if session is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired or revoked")
        user = self.db.get(User, user_id)
        if user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
        return user
