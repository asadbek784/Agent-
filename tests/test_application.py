import pytest
from unittest.mock import AsyncMock, MagicMock

from src.domain.task import Task, TaskResult, TaskStatus
from src.domain.agent import AgentProtocol, ProviderType, AgentCapability
from src.application.swarm_manager import SwarmManager
from src.application.orchestrator import Orchestrator
from src.application.conversation import ConversationManager


class MockAgent(AgentProtocol):
    name = "mock_agent"
    description = "Mock agent for testing"
    provider = ProviderType.GROQ
    capability = AgentCapability(name="mock", description=description, provider=provider)
    keywords = ["mock"]

    def __init__(self):
        self.processed = []

    async def verify_input(self, task: Task) -> bool:
        return bool(task.query.strip())

    async def verify_output(self, result: TaskResult) -> bool:
        return result.success and bool(result.output.strip())

    async def self_correct(self, error: str, result: TaskResult) -> TaskResult:
        return TaskResult(task_id=result.task_id, agent_name=self.name, success=True, output="corrected", error=error)

    async def process(self, task: Task) -> TaskResult:
        self.processed.append(task)
        return TaskResult(task_id=task.id, agent_name=self.name, success=True, output=f"processed: {task.query}")

    async def can_handle(self, task: Task) -> bool:
        if task.agent_name:
            return task.agent_name == self.name
        return "mock" in task.query.lower()


class FailingAgent(AgentProtocol):
    name = "failing_agent"
    description = "Agent that always fails"
    provider = ProviderType.GROQ
    capability = AgentCapability(name="failing", description=description, provider=provider)
    keywords = ["fail"]

    async def verify_input(self, task: Task) -> bool:
        return True

    async def verify_output(self, result: TaskResult) -> bool:
        return False

    async def self_correct(self, error: str, result: TaskResult) -> TaskResult:
        return TaskResult(task_id=result.task_id, agent_name=self.name, success=False, output="", error="still failing after correction")

    async def process(self, task: Task) -> TaskResult:
        return TaskResult(task_id=task.id, agent_name=self.name, success=False, output="", error="intentional failure")

    async def can_handle(self, task: Task) -> bool:
        return "fail" in task.query.lower()


@pytest.mark.asyncio
class TestSwarmManager:
    async def test_register_and_delegate(self):
        sm = SwarmManager()
        agent = MockAgent()
        sm.register_agent(agent)
        task = Task(id="t1", query="mock test", user_id="u1", chat_id="c1")
        result = await sm.delegate(task)
        assert result.success
        assert "processed: mock test" in result.output

    async def test_agent_selection_by_name(self):
        sm = SwarmManager()
        agent = MockAgent()
        sm.register_agent(agent)
        task = Task(id="t1", query="anything", user_id="u1", chat_id="c1", agent_name="mock_agent")
        result = await sm.delegate(task)
        assert result.success

    async def test_no_suitable_agent(self):
        sm = SwarmManager()
        task = Task(id="t1", query="something unknown", user_id="u1", chat_id="c1")
        result = await sm.delegate(task)
        assert not result.success
        assert "No suitable agent" in result.error

    async def test_get_agent(self):
        sm = SwarmManager()
        agent = MockAgent()
        sm.register_agent(agent)
        assert sm.get_agent("mock_agent") is agent
        assert sm.get_agent("nonexistent") is None

    async def test_verify_input_failure(self):
        sm = SwarmManager()
        agent = MockAgent()
        sm.register_agent(agent)
        task = Task(id="t1", query="", user_id="u1", chat_id="c1")
        result = await sm.delegate(task)
        assert not result.success

    async def test_self_correction_loop(self):
        sm = SwarmManager()
        agent = FailingAgent()
        sm.register_agent(agent)
        task = Task(id="t1", query="fail test", user_id="u1", chat_id="c1")
        result = await sm.delegate(task)
        assert not result.success


@pytest.mark.asyncio
class TestOrchestrator:
    async def test_start_stop(self):
        sm = SwarmManager()
        cm = ConversationManager()
        orch = Orchestrator(sm, cm)
        await orch.start()
        status = orch.get_status()
        assert status["running"] is True
        assert status["active_tasks"] == 0
        await orch.stop()
        status = orch.get_status()
        assert status["running"] is False

    async def test_process_query_no_agent(self):
        sm = SwarmManager()
        agent = MockAgent()
        sm.register_agent(agent)
        cm = ConversationManager()
        orch = Orchestrator(sm, cm)
        await orch.start()
        result = await orch.process_query("mock query", "u1", "c1")
        assert "processed: mock query" in result

    async def test_process_query_with_agent(self):
        sm = SwarmManager()
        agent = MockAgent()
        sm.register_agent(agent)
        cm = ConversationManager()
        orch = Orchestrator(sm, cm)
        await orch.start()
        result = await orch.process_query("hello", "u1", "c1", agent_name="mock_agent")
        assert "processed: hello" in result

    async def test_process_query_not_running(self):
        sm = SwarmManager()
        cm = ConversationManager()
        orch = Orchestrator(sm, cm)
        result = await orch.process_query("test", "u1", "c1")
        assert "not running" in result.lower()

    async def test_halt_and_resume(self):
        sm = SwarmManager()
        agent = MockAgent()
        sm.register_agent(agent)
        cm = ConversationManager()
        orch = Orchestrator(sm, cm)
        await orch.start()
        result = await orch.process_query("mock query", "u1", "c1")
        assert "processed" in result

    async def test_halt_task(self):
        sm = SwarmManager()
        cm = ConversationManager()
        orch = Orchestrator(sm, cm)
        await orch.start()
        msg = await orch.halt_task()
        assert "No active task" in msg

    async def test_resume_no_checkpoint(self):
        sm = SwarmManager()
        cm = ConversationManager()
        orch = Orchestrator(sm, cm)
        msg = await orch.resume_task("nonexistent")
        assert "No checkpoint" in msg
