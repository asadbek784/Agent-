import os
from groq import AsyncGroq

from src.infrastructure.providers.base import BaseProvider
from src.domain.provider import ProviderResponse


class GroqProvider(BaseProvider):
    name = "groq"
    _priority = 1

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        self.client = AsyncGroq(api_key=api_key) if api_key else None
        self.model = "llama-3.3-70b-versatile"

    async def is_available(self) -> bool:
        return self.client is not None

    async def generate(self, prompt: str, context: list[dict] | None = None) -> ProviderResponse:
        if not self.client:
            return ProviderResponse(content="", success=False, error="GROQ_API_KEY not configured", provider_name=self.name)

        messages = (context or []) + [{"role": "user", "content": prompt}]

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=4096,
            )
            return ProviderResponse(
                content=response.choices[0].message.content or "",
                success=True,
                model=self.model,
                provider_name=self.name,
            )
        except Exception as e:
            return ProviderResponse(content="", success=False, error=str(e), provider_name=self.name)
