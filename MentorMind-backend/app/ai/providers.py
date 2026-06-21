from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

import httpx
from pydantic import BaseModel, ValidationError


@dataclass(frozen=True)
class AIMessage:
    role: str
    content: str


class AIProvider(ABC):
    @abstractmethod
    async def generate(self, messages: list[AIMessage]) -> str:
        raise NotImplementedError

    async def generate_structured(self, messages: list[AIMessage], schema: type[BaseModel]) -> BaseModel:
        raw = await self.generate(messages)
        return schema.model_validate_json(raw)


class OllamaProvider(AIProvider):
    def __init__(self, base_url: str, model: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model

    async def generate(self, messages: list[AIMessage]) -> str:
        prompt = "\n".join(f"{message.role}: {message.content}" for message in messages)
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json={"model": self.model, "prompt": prompt, "stream": False},
                )
                response.raise_for_status()
                payload = response.json()
                generated = payload.get("response")
                if isinstance(generated, str) and generated.strip():
                    return generated.strip()
        except httpx.HTTPError:
            pass
        return f"[Ollama unavailable: deterministic fallback]\n{prompt}"

    async def generate_structured(self, messages: list[AIMessage], schema: type[BaseModel]) -> BaseModel:
        prompt = "\n".join(f"{message.role}: {message.content}" for message in messages)
        try:
            async with httpx.AsyncClient(timeout=8) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False,
                        "format": schema.model_json_schema(),
                    },
                )
                response.raise_for_status()
                payload: dict[str, Any] = response.json()
                generated = payload.get("response")
                if isinstance(generated, str):
                    return schema.model_validate_json(generated)
                return schema.model_validate(generated)
        except (httpx.HTTPError, ValidationError, ValueError, TypeError):
            return await super().generate_structured(messages, schema)


class DeterministicProvider(AIProvider):
    async def generate(self, messages: list[AIMessage]) -> str:
        return "\n".join(f"{message.role}: {message.content}" for message in messages)
