import asyncio
from typing import Optional

from src.domain.task import Task, TaskResult, TaskStatus
from src.domain.agent import AgentProtocol
from src.infrastructure.providers.provider_manager import ProviderManager
from src.infrastructure.logging.logger import logger


MAX_CONCURRENT_AGENTS = 3
MAX_QUEUE_SIZE = 10
MAX_CORRECTIONS = 3


class SwarmManager:
    def __init__(self, provider_manager: ProviderManager | None = None):
        self.agents: dict[str, AgentProtocol] = {}
        self.provider_manager = provider_manager or ProviderManager()
        self.queue: asyncio.Queue[Task] = asyncio.Queue(maxsize=MAX_QUEUE_SIZE)
        self._semaphore = asyncio.Semaphore(MAX_CONCURRENT_AGENTS)
        self._rate_limiter: list[float] = []

    def register_agent(self, agent: AgentProtocol):
        self.agents[agent.name] = agent
        logger.info(f"Agent registered: {agent.name} [{agent.description}]")

    def get_agent(self, name: str) -> Optional[AgentProtocol]:
        return self.agents.get(name)

    async def delegate(self, task: Task) -> TaskResult:
        selected = await self._select_agent(task)
        if not selected:
            return TaskResult(
                task_id=task.id,
                agent_name="tynex",
                success=True,
                output=(
                    "👋 Salom! Men TYNEX Agent Swarm — 14 ta ixtisoslashgan agentdan iborat jamoa.\n\n"
                    "Nima qila olaman:\n"
                    "  • /ask <savol> — istalgan savolga javob berish\n"
                    "  • /agent <ism> <savol> — ma'lum agentga murojaat\n"
                    "  • /status — swarm holatini ko'rish\n"
                    "  • /help — barcha buyruqlar\n\n"
                    "Agentlar: code_generator, code_reviewer, debug_agent, test_agent, "
                    "documenter, security_auditor, architecture_advisor, devops, "
                    "data_analyst, ui_ux_advisor, research_agent, integration_agent, "
                    "performance_agent, meta_agent\n\n"
                    "Misol: /ask Python'da fayl o'qish"
                ),
                error="",
            )

        await self._check_rate_limit()
        async with self._semaphore:
            agent = self.agents[selected]
            if not await agent.verify_input(task):
                return TaskResult(
                    task_id=task.id,
                    agent_name=selected,
                    success=False,
                    output="",
                    error="Task input verification failed",
                )

            result = await agent.process(task)

            corrections = 0
            while corrections < MAX_CORRECTIONS and not await agent.verify_output(result):
                if not result.error:
                    break
                logger.info(f"{selected}: verification failed, correcting (attempt {corrections + 1})")
                result = await agent.self_correct(result.error, result)
                corrections += 1

            return result

    async def _select_agent(self, task: Task) -> Optional[str]:
        matches: list[tuple[str, int]] = []
        for name, agent in self.agents.items():
            if await agent.can_handle(task):
                score = self._score_match(agent, task)
                matches.append((name, score))
        if not matches:
            logger.info(f"No specific agent matched, using default")
            return "code_generator"
        matches.sort(key=lambda x: x[1], reverse=True)
        return matches[0][0]

    def _score_match(self, agent: AgentProtocol, task: Task) -> int:
        if task.agent_name == agent.name:
            return 100
        score = 0
        query_lower = task.query.lower()
        if hasattr(agent, 'keywords'):
            for kw in agent.keywords:
                if kw in query_lower:
                    score += 10
        return score

    async def _check_rate_limit(self):
        now = asyncio.get_event_loop().time()
        self._rate_limiter = [t for t in self._rate_limiter if now - t < 60]
        if len(self._rate_limiter) >= 30:
            wait = 60 - (now - self._rate_limiter[0])
            if wait > 0:
                logger.warning(f"Rate limit reached, waiting {wait:.1f}s")
                await asyncio.sleep(wait)
        self._rate_limiter.append(now)

    async def enqueue(self, task: Task) -> bool:
        try:
            await self.queue.put(task)
            return True
        except asyncio.QueueFull:
            logger.warning("Queue is full")
            return False
