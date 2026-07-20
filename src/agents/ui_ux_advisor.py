from src.domain.agent import ProviderType, AgentCapability
from src.agents.base_agent import BaseAgent
from src.infrastructure.providers.provider_manager import ProviderManager


class UIUXAdvisorAgent(BaseAgent):
    name = "ui_ux_advisor"
    description = "Provides interface design recommendations"
    provider = ProviderType.CLOUDFLARE
    capability = AgentCapability(name="ui_ux_advice", description=description, provider=provider)
    keywords = ["ui", "ux", "design", "interface", "user experience", "accessibility", "figma", "mockup", "wireframe"]
    system_prompt = "You are a UI/UX Advisor agent. Recommend interface designs, accessibility improvements, user flows, and interaction patterns."

    def __init__(self, provider_manager: ProviderManager | None = None):
        super().__init__(provider_manager)
