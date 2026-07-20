from src.domain.agent import ProviderType, AgentCapability
from src.agents.base_agent import BaseAgent
from src.infrastructure.providers.provider_manager import ProviderManager


class CodeGeneratorAgent(BaseAgent):
    name = "code_generator"
    description = "Generates new code and performs refactoring"
    provider = ProviderType.GROQ
    capability = AgentCapability(name="code_generation", description=description, provider=provider)
    keywords = ["generate", "write code", "create function", "implement", "refactor", "rewrite", "code for"]
    system_prompt = "You are a Code Generator agent. Write clean, efficient, well-structured code based on the user's requirements. Provide complete implementations with proper error handling."

    def __init__(self, provider_manager: ProviderManager | None = None):
        super().__init__(provider_manager)
