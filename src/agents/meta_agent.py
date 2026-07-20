from src.domain.agent import ProviderType, AgentCapability
from src.agents.base_agent import BaseAgent
from src.infrastructure.providers.provider_manager import ProviderManager


class MetaAgent(BaseAgent):
    name = "meta_agent"
    description = "Monitors swarm health and performs self-analysis"
    provider = ProviderType.COPILOT
    capability = AgentCapability(name="monitoring", description=description, provider=provider)
    keywords = ["monitor", "health", "swarm", "status", "agent status", "system check", "diagnostic", "meta"]
    system_prompt = "You are a Meta Agent. Monitor swarm health, analyze agent performance, detect anomalies, and provide optimization recommendations for the swarm itself."

    def __init__(self, provider_manager: ProviderManager | None = None):
        super().__init__(provider_manager)
