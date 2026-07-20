import os
import httpx

from src.infrastructure.providers.base import BaseProvider
from src.domain.provider import ProviderResponse


class CopilotProvider(BaseProvider):
    name = "copilot"
    _priority = 3

    def __init__(self):
        self.api_key = os.getenv("COPILOT_API_KEY")
        self.api_url = "https://api.githubcopilot.com/chat/completions"

    async def is_available(self) -> bool:
        return bool(self.api_key)

    async def generate(self, prompt: str, context: list[dict] | None = None) -> ProviderResponse:
        if not self.api_key:
            return ProviderResponse(content="", success=False, error="COPILOT_API_KEY not configured", provider_name=self.name)

        messages = (context or []) + [{"role": "user", "content": prompt}]

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.api_url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={"model": "gpt-4o", "messages": messages},
                    timeout=60,
                )
                data = response.json()
                content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                return ProviderResponse(
                    content=content,
                    success=bool(content),
                    model="gpt-4o",
                    provider_name=self.name,
                )
        except Exception as e:
            return ProviderResponse(content="", success=False, error=str(e), provider_name=self.name)
