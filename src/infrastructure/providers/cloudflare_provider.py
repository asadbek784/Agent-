import os
import httpx

from src.infrastructure.providers.base import BaseProvider
from src.domain.provider import ProviderResponse


class CloudflareProvider(BaseProvider):
    name = "cloudflare"
    _priority = 2

    def __init__(self):
        self.api_key = os.getenv("CLOUDFLARE_API_KEY")
        self.account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
        self.model = "@cf/meta/llama-2-7b-chat-int8"
        self.base_url = f"https://api.cloudflare.com/client/v4/accounts/{self.account_id}/ai/run"

    async def is_available(self) -> bool:
        return bool(self.api_key and self.account_id)

    async def generate(self, prompt: str, context: list[dict] | None = None) -> ProviderResponse:
        if not self.api_key or not self.account_id:
            return ProviderResponse(content="", success=False, error="Cloudflare credentials not configured", provider_name=self.name)

        messages = (context or []) + [{"role": "user", "content": prompt}]

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/{self.model}",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    json={"messages": messages},
                    timeout=60,
                )
                data = response.json()
                if response.is_success and data.get("success"):
                    return ProviderResponse(
                        content=data["result"]["response"],
                        success=True,
                        model=self.model,
                        provider_name=self.name,
                    )
                return ProviderResponse(
                    content="", success=False,
                    error=data.get("errors", [{"message": "Unknown error"}])[0]["message"],
                    provider_name=self.name,
                )
        except Exception as e:
            return ProviderResponse(content="", success=False, error=str(e), provider_name=self.name)
