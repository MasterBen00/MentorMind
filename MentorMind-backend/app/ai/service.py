from app.ai.providers import AIMessage, AIProvider, OllamaProvider
from app.core.config import settings


def get_ai_provider() -> AIProvider:
    return OllamaProvider(settings.ollama_base_url, settings.ollama_model)


class AICompletionService:
    def __init__(self, provider: AIProvider | None = None) -> None:
        self.provider = provider or get_ai_provider()

    async def complete(self, system: str, user: str) -> str:
        return await self.provider.generate([AIMessage(role="system", content=system), AIMessage(role="user", content=user)])
