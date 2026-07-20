import pytest
from src.domain.task import Task, TaskResult
from src.domain.agent import ProviderType, AgentCapability
from src.agents.base_agent import BaseAgent
from src.agents.code_generator import CodeGeneratorAgent
from src.agents.code_reviewer import CodeReviewerAgent
from src.agents.debug_agent import DebugAgent
from src.agents.test_agent import TestAgent
from src.agents.security_auditor import SecurityAuditorAgent
from src.agents.meta_agent import MetaAgent
from src.agents.research_agent import ResearchAgent


class TestBaseAgent:
    @pytest.mark.asyncio
    async def test_verify_input_valid(self):
        agent = CodeGeneratorAgent()
        valid = Task(id="t1", query="generate code", user_id="u1", chat_id="c1")
        assert await agent.verify_input(valid)

    @pytest.mark.asyncio
    async def test_verify_input_empty(self):
        agent = CodeGeneratorAgent()
        invalid = Task(id="t2", query="", user_id="u1", chat_id="c1")
        assert not await agent.verify_input(invalid)

    @pytest.mark.asyncio
    async def test_verify_output_success(self):
        agent = CodeGeneratorAgent()
        good = TaskResult(task_id="t1", agent_name="code_generator", success=True, output="some code")
        assert await agent.verify_output(good)

    @pytest.mark.asyncio
    async def test_verify_output_empty(self):
        agent = CodeGeneratorAgent()
        empty = TaskResult(task_id="t2", agent_name="code_generator", success=True, output="")
        assert not await agent.verify_output(empty)

    @pytest.mark.asyncio
    async def test_verify_output_failed(self):
        agent = CodeGeneratorAgent()
        failed = TaskResult(task_id="t3", agent_name="code_generator", success=False, output="", error="err")
        assert not await agent.verify_output(failed)


class TestAgentKeywords:
    def test_code_generator_keywords(self):
        agent = CodeGeneratorAgent()
        assert "generate" in agent.keywords
        assert "implement" in agent.keywords

    def test_code_reviewer_keywords(self):
        agent = CodeReviewerAgent()
        assert "review" in agent.keywords
        assert "optimize" in agent.keywords

    def test_debug_agent_keywords(self):
        agent = DebugAgent()
        assert "debug" in agent.keywords
        assert "error" in agent.keywords

    def test_test_agent_keywords(self):
        agent = TestAgent()
        assert "test" in agent.keywords
        assert "pytest" in agent.keywords

    def test_security_auditor_keywords(self):
        agent = SecurityAuditorAgent()
        assert "security" in agent.keywords
        assert "vulnerability" in agent.keywords

    def test_research_agent_keywords(self):
        agent = ResearchAgent()
        assert "research" in agent.keywords
        assert "compare" in agent.keywords

    def test_meta_agent_keywords(self):
        agent = MetaAgent()
        assert "monitor" in agent.keywords
        assert "health" in agent.keywords


@pytest.mark.asyncio
class TestAgentCanHandle:
    async def test_code_generator_matches(self):
        agent = CodeGeneratorAgent()
        task = Task(id="t1", query="generate a fibonacci function", user_id="u1", chat_id="c1")
        assert await agent.can_handle(task)

    async def test_code_generator_no_match(self):
        agent = CodeGeneratorAgent()
        task = Task(id="t1", query="what is the weather like", user_id="u1", chat_id="c1")
        assert not await agent.can_handle(task)

    async def test_agent_name_exact_match(self):
        agent = CodeGeneratorAgent()
        task = Task(id="t1", query="anything", user_id="u1", chat_id="c1", agent_name="code_generator")
        assert await agent.can_handle(task)

    async def test_agent_name_wrong_agent(self):
        agent = CodeGeneratorAgent()
        task = Task(id="t1", query="anything", user_id="u1", chat_id="c1", agent_name="debug_agent")
        assert not await agent.can_handle(task)

    async def test_debug_agent_matches_error(self):
        agent = DebugAgent()
        task = Task(id="t1", query="fix this error in my code", user_id="u1", chat_id="c1")
        assert await agent.can_handle(task)


class TestAgentNames:
    def test_code_generator_name(self):
        assert CodeGeneratorAgent().name == "code_generator"

    def test_code_reviewer_name(self):
        assert CodeReviewerAgent().name == "code_reviewer"

    def test_debug_agent_name(self):
        assert DebugAgent().name == "debug_agent"

    def test_test_agent_name(self):
        assert TestAgent().name == "test_agent"

    def test_security_auditor_name(self):
        assert SecurityAuditorAgent().name == "security_auditor"

    def test_research_agent_name(self):
        assert ResearchAgent().name == "research_agent"

    def test_meta_agent_name(self):
        assert MetaAgent().name == "meta_agent"


class TestAgentProvider:
    def test_code_generator_provider(self):
        assert CodeGeneratorAgent().provider == ProviderType.GROQ

    def test_debug_agent_provider(self):
        assert DebugAgent().provider == ProviderType.CLOUDFLARE

    def test_meta_agent_provider(self):
        assert MetaAgent().provider == ProviderType.COPILOT
