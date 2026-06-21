from uuid import UUID

from pydantic import BaseModel, Field


class DocumentIngestRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=255)
    content_type: str = "text/plain"
    text: str = Field(min_length=1)


class DocumentRead(BaseModel):
    id: UUID
    filename: str
    content_type: str
    chunk_count: int


class RagSearchRequest(BaseModel):
    query: str = Field(min_length=1)


class RagSearchResult(BaseModel):
    document_id: UUID
    chunk_index: int
    content: str

