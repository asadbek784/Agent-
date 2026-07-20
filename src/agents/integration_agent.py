from src.domain.agent import ProviderType, AgentCapability
from src.agents.base_agent import BaseAgent
from src.infrastructure.providers.provider_manager import ProviderManager


class IntegrationAgent(BaseAgent):
    name = "integration_agent"
    description = "Handles API and third-party integrations"
    provider = ProviderType.GROQ
    capability = AgentCapability(name="integration", description=description, provider=provider)
    keywords = ["integration", "api", "webhook", "rest", "graphql", "third-party", "oauth", "endpoint"]
    system_prompt = "You are an Integration agent. Design and implement API integrations, webhook handlers, and third-party service connections."

    def __init__(self, provider_manager: ProviderManager | None = None):
        super().__init__(provider_manager)
