from abc import ABC
from typing import Optional

from src.domain.agent import AgentProtocol, ProviderType, AgentCapability
from src.domain.task import Task, TaskResult
from src.infrastructure.providers.provider_manager import ProviderManager
from src.domain.provider import ProviderProtocol
from src.infrastructure.logging.logger import logger


class BaseAgent(AgentProtocol, ABC):
    name: str = ""
    description: str = ""
    provider: ProviderType = ProviderType.GROQ
    capability: AgentCapability = None
    system_prompt: str = ""
    keywords: list[str] = []

    def __init__(self, provider_manager: ProviderManager | None = None):
        self._provider_manager = provider_manager or ProviderManager()
        self._provider_instance: Optional[ProviderProtocol] = None

    async def _get_provider(self) -> ProviderProtocol:
        provider_map = {
            ProviderType.GROQ: 1,
            ProviderType.CLOUDFLARE: 2,
            ProviderType.COPILOT: 3,
        }
        target_priority = provider_map.get(self.provider, 1)
        provider = await self._provider_manager.get_by_priority(target_priority)
        if provider:
            self._provider_instance = provider
            return provider
        best = await self._provider_manager.get_best_available()
        if best:
            self._provider_instance = best
            logger.info(f"{self.name} falling back to {best.name}")
            return best
        raise RuntimeError("No provider available")

    async def verify_input(self, task: Task) -> bool:
        if not task.query or not task.query.strip():
            logger.warning(f"{self.name}: empty task query")
            return False
        return True

    async def verify_output(self, result: TaskResult) -> bool:
        if not result.success:
            return False
        if not result.output or not result.output.strip():
            return False
        return True

    async def self_correct(self, error: str, result: TaskResult) -> TaskResult:
        logger.info(f"{self.name} self-correcting: {error[:60]}")
        corrected = await self.process(Task(
            id=result.task_id,
            query=f"Fix this error: {error}\n\nPrevious attempt output:\n{result.output}",
            user_id="system",
            chat_id="system",
        ))
        corrected.corrections_count = result.corrections_count + 1
        return corrected

    async def can_handle(self, task: Task) -> bool:
        if task.agent_name:
            return task.agent_name == self.name
        if not self.keywords:
            return False
        query_lower = task.query.lower()
        return any(kw in query_lower for kw in self.keywords)

    async def process(self, task: Task) -> TaskResult:
        logger.info(f"{self.name} processing task {task.id}")
        try:
            provider = await self._get_provider()
            context = task.context or []
            full_prompt = f"{self.system_prompt}\n\nUser query: {task.query}" if self.system_prompt else task.query
            response = await provider.generate(full_prompt, context)
            result = TaskResult(
                task_id=task.id,
                agent_name=self.name,
                success=response.success,
                output=response.content,
                error=response.error,
                provider_used=response.provider_name,
            )
            if result.success and not await self.verify_output(result):
                return await self.self_correct("Output verification failed", result)
            return result
        except Exception as e:
            logger.error(f"{self.name} error: {e}")
            return TaskResult(task_id=task.id, agent_name=self.name, success=False, output="", error=str(e))
