from uuid import UUID

from pydantic import BaseModel, EmailStr


class UserRead(BaseModel):
    id: UUID
    email: EmailStr
    display_name: str | None
    preferred_learning_style: str

    model_config = {"from_attributes": True}

