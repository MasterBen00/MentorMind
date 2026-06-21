import httpx
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings


class IntegrationValidationService:
    def __init__(self, db: Session) -> None:
        self.db = db

    async def validate(self) -> dict[str, object]:
        return {
            "resend": self._resend_status(),
            "ollama": await self._ollama_status(),
            "database": self._database_status(),
        }

    def _resend_status(self) -> dict[str, object]:
        return {
            "configured": bool(settings.resend_api_key),
            "from_email": settings.auth_from_email,
            "ready": bool(settings.resend_api_key and settings.auth_from_email),
        }

    async def _ollama_status(self) -> dict[str, object]:
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.get(f"{settings.ollama_base_url.rstrip('/')}/api/tags")
                response.raise_for_status()
                models = response.json().get("models", [])
                model_names = [model.get("name", "") for model in models if isinstance(model, dict)]
                return {
                    "reachable": True,
                    "generation_model": settings.ollama_model,
                    "embedding_model": settings.ollama_embedding_model,
                    "models": model_names,
                    "ready": any(settings.ollama_model in name for name in model_names),
                }
        except httpx.HTTPError as exc:
            return {"reachable": False, "ready": False, "error": str(exc)}

    def _database_status(self) -> dict[str, object]:
        dialect = self.db.bind.dialect.name if self.db.bind is not None else "unknown"
        pgvector_ready = False
        if dialect == "postgresql":
            try:
                pgvector_ready = bool(self.db.scalar(text("SELECT EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'vector')")))
            except Exception:
                pgvector_ready = False
        return {
            "dialect": dialect,
            "pgvector_ready": pgvector_ready,
            "ready": dialect == "postgresql" and pgvector_ready,
        }
