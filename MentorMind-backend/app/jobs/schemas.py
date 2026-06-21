from uuid import UUID

from pydantic import BaseModel


class JobRead(BaseModel):
    id: UUID
    job_type: str
    status: str
    input_json: str
    result_json: str | None
    error: str | None

    model_config = {"from_attributes": True}

