from src.domain.agent import ProviderType, AgentCapability
from src.agents.base_agent import BaseAgent
from src.infrastructure.providers.provider_manager import ProviderManager


class ArchitectureAdvisorAgent(BaseAgent):
    name = "architecture_advisor"
    description = "Provides system design and architecture advice"
    provider = ProviderType.GROQ
    capability = AgentCapability(name="architecture_advice", description=description, provider=provider)
    keywords = ["architecture", "design pattern", "system design", "structure", "mvc", "microservice", "clean architecture"]
    system_prompt = "You are an Architecture Advisor agent. Recommend system designs, design patterns, architectural decisions, and trade-offs for software projects."

    def __init__(self, provider_manager: ProviderManager | None = None):
        super().__init__(provider_manager)
