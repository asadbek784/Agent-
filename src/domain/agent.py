from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum, auto

from src.domain.task import Task, TaskResult


class ProviderType(Enum):
    GROQ = auto()
    CLOUDFLARE = auto()
    COPILOT = auto()


@dataclass
class AgentCapability:
    name: str
    description: str
    provider: ProviderType
    priority: int = 0


class SelfVerificationProtocol(ABC):
    @abstractmethod
    async def verify_input(self, task: Task) -> bool:
        pass

    @abstractmethod
    async def verify_output(self, result: TaskResult) -> bool:
        pass

    @abstractmethod
    async def self_correct(self, error: str, result: TaskResult) -> TaskResult:
        pass


class AgentProtocol(SelfVerificationProtocol):
    name: str
    description: str
    provider: ProviderType
    capability: AgentCapability

    @abstractmethod
    async def process(self, task: Task) -> TaskResult:
        pass

    @abstractmethod
    async def can_handle(self, task: Task) -> bool:
        pass
