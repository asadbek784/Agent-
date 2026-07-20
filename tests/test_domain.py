import pytest
from datetime import datetime
from src.domain.task import Task, TaskResult, TaskStatus, TaskPriority
from src.domain.agent import ProviderType, AgentCapability, AgentProtocol
from src.domain.chat import ChatMessage, Conversation
from src.domain.provider import ProviderProtocol, ProviderResponse


class TestTask:
    def test_task_creation(self):
        task = Task(id="t1", query="hello", user_id="u1", chat_id="c1")
        assert task.id == "t1"
        assert task.query == "hello"
        assert task.status == TaskStatus.PENDING
        assert task.priority == TaskPriority.MEDIUM

    def test_task_defaults(self):
        task = Task(id="t1", query="test", user_id="u1", chat_id="c1")
        assert task.agent_name is None
        assert task.context == []
        assert task.parent_task_id is None

    def test_task_status_transitions(self):
        task = Task(id="t1", query="q", user_id="u1", chat_id="c1")
        task.status = TaskStatus.RUNNING
        assert task.status == TaskStatus.RUNNING
        task.status = TaskStatus.HALTED
        assert task.status == TaskStatus.HALTED
        task.status = TaskStatus.COMPLETED
        assert task.status == TaskStatus.COMPLETED
        task.status = TaskStatus.FAILED
        assert task.status == TaskStatus.FAILED


class TestTaskResult:
    def test_success_result(self):
        result = TaskResult(task_id="t1", agent_name="test", success=True, output="done")
        assert result.success
        assert result.output == "done"
        assert result.error is None
        assert result.corrections_count == 0

    def test_failure_result(self):
        result = TaskResult(task_id="t1", agent_name="test", success=False, output="", error="something broke")
        assert not result.success
        assert result.error == "something broke"

    def test_corrections_tracking(self):
        result = TaskResult(task_id="t1", agent_name="test", success=True, output="ok", corrections_count=2)
        assert result.corrections_count == 2


class TestProviderType:
    def test_provider_values(self):
        assert ProviderType.GROQ.name == "GROQ"
        assert ProviderType.CLOUDFLARE.name == "CLOUDFLARE"
        assert ProviderType.COPILOT.name == "COPILOT"


class TestAgentCapability:
    def test_capability_creation(self):
        cap = AgentCapability(name="test", description="test agent", provider=ProviderType.GROQ)
        assert cap.name == "test"
        assert cap.provider == ProviderType.GROQ
        assert cap.priority == 0


class TestProviderResponse:
    def test_success_response(self):
        resp = ProviderResponse(content="hello", success=True, model="llama", provider_name="groq")
        assert resp.content == "hello"
        assert resp.success
        assert resp.model == "llama"

    def test_error_response(self):
        resp = ProviderResponse(content="", success=False, error="API error")
        assert not resp.success
        assert resp.error == "API error"


class TestChatMessage:
    def test_message_creation(self):
        msg = ChatMessage(id=1, user_id="u1", chat_id="c1", message="hi", role="user")
        assert msg.role == "user"
        assert msg.message == "hi"

    def test_message_with_agent(self):
        msg = ChatMessage(id=2, user_id="u1", chat_id="c1", message="hello", role="assistant", agent_name="code_generator")
        assert msg.agent_name == "code_generator"


class TestConversation:
    def test_conversation_creation(self):
        conv = Conversation(id="conv1", user_id="u1", chat_id="c1")
        assert conv.is_active
        assert len(conv.messages) == 0
