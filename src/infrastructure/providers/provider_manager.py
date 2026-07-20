from loguru import logger
from src.domain.provider import ProviderResponse
from src.infrastructure.providers.base import BaseProvider
from src.infrastructure.providers.groq_provider import GroqProvider
from src.infrastructure.providers.cloudflare_provider import CloudflareProvider
from src.infrastructure.providers.copilot_provider import CopilotProvider


class ProviderManager:
    def __init__(self):
        self._providers: list[BaseProvider] = []
        self._init_providers()

    def _init_providers(self) -> None:
        providers = [
            GroqProvider(),
            CloudflareProvider(),
            CopilotProvider(),
        ]
        self._providers = sorted(providers, key=lambda p: p.priority)
        for p in self._providers:
            logger.info(f"Provider registered: {p.name} (priority {p.priority})")

    async def get_best_available(self) -> BaseProvider | None:
        for provider in self._providers:
            if await provider.is_available():
                return provider
        return None

    async def generate_with_fallback(self, prompt: str, context: list[dict] | None = None) -> ProviderResponse:
        errors = []
        for provider in self._providers:
            if not await provider.is_available():
                errors.append(f"{provider.name}: not configured")
                continue
            logger.info(f"Trying provider: {provider.name}")
            result = await provider.generate(prompt, context)
            if result.success:
                logger.info(f"Provider {provider.name} succeeded")
                return result
            errors.append(f"{provider.name}: {result.error}")
            logger.warning(f"Provider {provider.name} failed: {result.error}")

        return ProviderResponse(
            content="",
            success=False,
            error=f"All providers failed: {'; '.join(errors)}",
        )

    async def get_by_priority(self, target_priority: int) -> BaseProvider | None:
        for p in self._providers:
            if p.priority == target_priority and await p.is_available():
                return p
        return None

    async def generate_with_preferred(self, prompt: str, preferred_priority: int, context: list[dict] | None = None) -> ProviderResponse:
        for provider in self._providers:
            if provider.priority < preferred_priority:
                continue
            if not await provider.is_available():
                continue
            logger.info(f"Trying preferred provider: {provider.name}")
            result = await provider.generate(prompt, context)
            if result.success:
                return result

        return await self.generate_with_fallback(prompt, context)
