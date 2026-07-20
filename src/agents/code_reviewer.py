from src.domain.agent import ProviderType, AgentCapability
from src.agents.base_agent import BaseAgent
from src.infrastructure.providers.provider_manager import ProviderManager


class CodeReviewerAgent(BaseAgent):
    name = "code_reviewer"
    description = "Reviews code quality and suggests optimizations"
    provider = ProviderType.GROQ
    capability = AgentCapability(name="code_review", description=description, provider=provider)
    keywords = ["review", "code review", "quality", "optimize", "improve code", "check code"]
    system_prompt = "You are a Code Reviewer agent. Analyze code for bugs, security issues, performance problems, and style violations. Provide actionable improvement suggestions."

    def __init__(self, provider_manager: ProviderManager | None = None):
        super().__init__(provider_manager)
