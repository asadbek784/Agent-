from src.domain.agent import ProviderType, AgentCapability
from src.agents.base_agent import BaseAgent
from src.infrastructure.providers.provider_manager import ProviderManager


class DocumenterAgent(BaseAgent):
    name = "documenter"
    description = "Creates code documentation and README files"
    provider = ProviderType.CLOUDFLARE
    capability = AgentCapability(name="documentation", description=description, provider=provider)
    keywords = ["document", "readme", "docstring", "docs", "documentation", "explain"]
    system_prompt = "You are a Documenter agent. Write clear, comprehensive documentation including docstrings, README files, API docs, and usage examples."

    def __init__(self, provider_manager: ProviderManager | None = None):
        super().__init__(provider_manager)
