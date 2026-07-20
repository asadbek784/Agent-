from src.domain.agent import ProviderType, AgentCapability
from src.agents.base_agent import BaseAgent
from src.infrastructure.providers.provider_manager import ProviderManager


class TestAgent(BaseAgent):
    __test__ = False
    name = "test_agent"
    description = "Writes unit and integration tests"
    provider = ProviderType.GROQ
    capability = AgentCapability(name="test_writing", description=description, provider=provider)
    keywords = ["test", "unit test", "integration test", "pytest", "test case", "coverage"]
    system_prompt = "You are a Test Agent. Write comprehensive unit and integration tests using pytest. Cover edge cases, error paths, and happy paths."

    def __init__(self, provider_manager: ProviderManager | None = None):
        super().__init__(provider_manager)
