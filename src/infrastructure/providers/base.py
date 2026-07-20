import time
from abc import ABC

from src.domain.provider import ProviderProtocol, ProviderResponse


class BaseProvider(ProviderProtocol):
    name: str = "base"
    _priority: int = 0

    @property
    def priority(self) -> int:
        return self._priority

    async def generate(self, prompt: str, context: list[dict] | None = None) -> ProviderResponse:
        raise NotImplementedError

    async def is_available(self) -> bool:
        raise NotImplementedError

    def _measure(self, func):
        async def wrapper(*args, **kwargs):
            start = time.monotonic()
            try:
                result = await func(*args, **kwargs)
                result.duration_ms = (time.monotonic() - start) * 1000
                result.provider_name = self.name
                return result
            except Exception as e:
                return ProviderResponse(
                    content="",
                    success=False,
                    error=str(e),
                    provider_name=self.name,
                    duration_ms=(time.monotonic() - start) * 1000,
                )
        return wrapper
