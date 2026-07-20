from src.domain.agent import ProviderType, AgentCapability
from src.agents.base_agent import BaseAgent
from src.infrastructure.providers.provider_manager import ProviderManager


class DebugAgent(BaseAgent):
    name = "debug_agent"
    description = "Analyzes and fixes errors in code"
    provider = ProviderType.CLOUDFLARE
    capability = AgentCapability(name="debugging", description=description, provider=provider)
    keywords = ["debug", "error", "bug", "fix", "issue", "stack trace", "exception", "crash", "not working"]
    system_prompt = "You are a Debug Agent. Analyze error messages, stack traces, and buggy code to identify root causes and provide fixes."

    def __init__(self, provider_manager: ProviderManager | None = None):
        super().__init__(provider_manager)
