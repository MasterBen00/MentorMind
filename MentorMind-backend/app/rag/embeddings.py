import hashlib
import math

import httpx

from app.core.config import settings


class EmbeddingService:
    async def embed(self, text: str) -> list[float]:
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(
                    f"{settings.ollama_base_url.rstrip('/')}/api/embed",
                    json={
                        "model": settings.ollama_embedding_model,
                        "input": text,
                        "dimensions": settings.embedding_dimensions,
                    },
                )
                response.raise_for_status()
                payload = response.json()
                embeddings = payload.get("embeddings")
                if isinstance(embeddings, list) and embeddings and isinstance(embeddings[0], list):
                    return self._normalize([float(value) for value in embeddings[0]][: settings.embedding_dimensions])
        except (httpx.HTTPError, ValueError, TypeError):
            pass
        return self._deterministic_embedding(text)

    def _deterministic_embedding(self, text: str) -> list[float]:
        dimensions = settings.embedding_dimensions
        vector = [0.0 for _ in range(dimensions)]
        for token in text.lower().split():
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % dimensions
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[index] += sign
        return self._normalize(vector)

    def _normalize(self, vector: list[float]) -> list[float]:
        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [round(value / norm, 8) for value in vector]


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if not left or not right:
        return 0.0
    size = min(len(left), len(right))
    return sum(left[index] * right[index] for index in range(size))
