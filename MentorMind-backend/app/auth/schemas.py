from pydantic import BaseModel, EmailStr

from app.users.schemas import UserRead


class MagicLinkRequest(BaseModel):
    email: EmailStr


class MagicLinkVerify(BaseModel):
    token: str


class MagicLinkRequested(BaseModel):
    message: str
    dev_magic_link: str | None = None


class AuthSession(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead

