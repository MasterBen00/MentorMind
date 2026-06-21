from pydantic import BaseModel


class ProviderResource(BaseModel):
    title: str
    url: str
    provider: str
    resource_type: str
    reason: str


class ProviderSearchResponse(BaseModel):
    provider: str
    query: str
    resources: list[ProviderResource]

