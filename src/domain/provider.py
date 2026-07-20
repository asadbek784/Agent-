from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ProviderResponse:
    content: str
    success: bool
    model: Optional[str] = None
    error: Optional[str] = None
    provider_name: Optional[str] = None
    duration_ms: Optional[float] = None


class ProviderProtocol(ABC):
    @abstractmethod
    async def generate(self, prompt: str, context: list[dict] | None = None) -> ProviderResponse:
        pass

    @abstractmethod
    async def is_available(self) -> bool:
        pass

    @property
    @abstractmethod
    def priority(self) -> int:
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        pass
