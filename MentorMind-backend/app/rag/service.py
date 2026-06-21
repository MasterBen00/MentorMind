import json
from uuid import UUID

from sqlalchemy import text, select
from sqlalchemy.orm import Session

from app.rag.embeddings import EmbeddingService, cosine_similarity
from app.rag.models import DocumentChunk, UploadedDocument
from app.rag.schemas import DocumentRead, RagSearchResult
from app.users.models import User


class RagService:
    def __init__(self, db: Session) -> None:
        self.db = db

    async def ingest_text(self, user: User, filename: str, content_type: str, text: str) -> DocumentRead:
        document = UploadedDocument(user_id=user.id, filename=filename, content_type=content_type)
        self.db.add(document)
        self.db.flush()
        chunks = self._chunk(text)
        embedder = EmbeddingService()
        for index, chunk in enumerate(chunks):
            embedding = await embedder.embed(chunk)
            chunk_row = DocumentChunk(
                document_id=document.id,
                chunk_index=index,
                content=chunk,
                embedding_provider="ollama-or-deterministic",
                embedding_json=json.dumps(embedding),
            )
            self.db.add(chunk_row)
            self.db.flush()
            if self.db.bind is not None and self.db.bind.dialect.name == "postgresql":
                self.db.execute(
                    text("UPDATE document_chunks SET embedding_vector = :embedding WHERE id = :chunk_id"),
                    {"embedding": "[" + ",".join(str(value) for value in embedding) + "]", "chunk_id": chunk_row.id},
                )
        self.db.commit()
        return DocumentRead(id=document.id, filename=document.filename, content_type=document.content_type, chunk_count=len(chunks))

    async def search(self, user: User, query: str) -> list[RagSearchResult]:
        terms = {term.lower() for term in query.split() if len(term) > 2}
        documents = set(
            self.db.scalars(select(UploadedDocument.id).where(UploadedDocument.user_id == user.id))
        )
        query_embedding = await EmbeddingService().embed(query)
        if documents and self.db.bind is not None and self.db.bind.dialect.name == "postgresql":
            vector_literal = "[" + ",".join(str(value) for value in query_embedding) + "]"
            rows = self.db.execute(
                text(
                    """
                    SELECT document_id, chunk_index, content
                    FROM document_chunks
                    WHERE document_id = ANY(:document_ids)
                    ORDER BY embedding_vector <=> CAST(:query_vector AS vector)
                    LIMIT 5
                    """
                ),
                {"document_ids": list(documents), "query_vector": vector_literal},
            ).all()
            return [
                RagSearchResult(document_id=row.document_id, chunk_index=row.chunk_index, content=row.content)
                for row in rows
            ]

        chunks = self.db.scalars(select(DocumentChunk).where(DocumentChunk.document_id.in_(documents))).all() if documents else []

        def score(chunk: DocumentChunk) -> float:
            keyword_score = sum(1 for term in terms if term in chunk.content.lower()) * 0.15
            embedding_score = 0.0
            if chunk.embedding_json:
                embedding_score = cosine_similarity(query_embedding, json.loads(chunk.embedding_json))
            return embedding_score + keyword_score

        ranked = sorted(
            chunks,
            key=score,
            reverse=True,
        )
        return [
            RagSearchResult(document_id=chunk.document_id, chunk_index=chunk.chunk_index, content=chunk.content)
            for chunk in ranked
            if score(chunk) > 0
        ][:5]

    def _chunk(self, text: str) -> list[str]:
        paragraphs = [paragraph.strip() for paragraph in text.splitlines() if paragraph.strip()]
        chunks: list[str] = []
        current = ""
        for paragraph in paragraphs or [text]:
            if len(current) + len(paragraph) > 900 and current:
                chunks.append(current)
                current = paragraph
            else:
                current = f"{current}\n\n{paragraph}".strip()
        if current:
            chunks.append(current)
        return chunks
