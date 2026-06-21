from datetime import timedelta
from hashlib import sha256
from hmac import compare_digest, new as hmac_new
from uuid import uuid4

import jwt

from app.core.config import settings
from app.shared.time import utc_now


def create_token(subject: str, minutes: int | None = None, token_type: str = "access") -> str:
    expires_at = utc_now() + timedelta(minutes=minutes or settings.access_token_minutes)
    payload = {"sub": subject, "type": token_type, "exp": expires_at, "iat": utc_now(), "jti": str(uuid4())}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_token_with_claims(subject: str, minutes: int | None = None, token_type: str = "access") -> tuple[str, dict[str, object]]:
    expires_at = utc_now() + timedelta(minutes=minutes or settings.access_token_minutes)
    payload = {"sub": subject, "type": token_type, "exp": expires_at, "iat": utc_now(), "jti": str(uuid4())}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm), payload


def decode_token(token: str) -> dict[str, object]:
    return jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])


def hash_token(token: str) -> str:
    return hmac_new(settings.jwt_secret_key.encode("utf-8"), token.encode("utf-8"), sha256).hexdigest()


def verify_token_hash(token: str, hashed_token: str) -> bool:
    return compare_digest(hash_token(token), hashed_token)
