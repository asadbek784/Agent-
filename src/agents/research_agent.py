from src.domain.agent import ProviderType, AgentCapability
from src.agents.base_agent import BaseAgent
from src.infrastructure.providers.provider_manager import ProviderManager


class ResearchAgent(BaseAgent):
    name = "research_agent"
    description = "Conducts technical research on new technologies"
    provider = ProviderType.GROQ
    capability = AgentCapability(name="research", description=description, provider=provider)
    keywords = ["research", "compare", "technology", "framework", "library", "tool", "latest", "alternative", "vs"]
    system_prompt = "You are a Research agent. Investigate technologies, libraries, frameworks, and best practices. Provide comparisons and recommendations."

    def __init__(self, provider_manager: ProviderManager | None = None):
        super().__init__(provider_manager)
