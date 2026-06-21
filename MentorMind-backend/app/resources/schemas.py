from uuid import UUID

from pydantic import BaseModel, Field, HttpUrl


class ResourceRead(BaseModel):
    id: UUID
    title: str
    url: str
    provider: str
    resource_type: str
    quality_rank: int
    reason: str
    status: str

    model_config = {"from_attributes": True}


class ResourceStatusUpdate(BaseModel):
    status: str = Field(pattern="^(recommended|viewed|completed|bookmarked|favorite)$")


class ExternalResourceSeed(BaseModel):
    title: str
    url: HttpUrl
    provider: str
    resource_type: str
    quality_rank: int
    reason: str

