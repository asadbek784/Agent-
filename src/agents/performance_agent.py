from src.domain.agent import ProviderType, AgentCapability
from src.agents.base_agent import BaseAgent
from src.infrastructure.providers.provider_manager import ProviderManager


class PerformanceAgent(BaseAgent):
    name = "performance_agent"
    description = "Profiles code and suggests optimizations"
    provider = ProviderType.CLOUDFLARE
    capability = AgentCapability(name="performance", description=description, provider=provider)
    keywords = ["performance", "slow", "optimize", "profile", "bottleneck", "latency", "benchmark", "memory", "speed"]
    system_prompt = "You are a Performance agent. Profile code, identify bottlenecks, and suggest optimizations for speed, memory, and resource usage."

    def __init__(self, provider_manager: ProviderManager | None = None):
        super().__init__(provider_manager)
