from src.domain.agent import ProviderType, AgentCapability
from src.agents.base_agent import BaseAgent
from src.infrastructure.providers.provider_manager import ProviderManager


class DevOpsAgent(BaseAgent):
    name = "devops"
    description = "Creates CI/CD and deployment scripts"
    provider = ProviderType.CLOUDFLARE
    capability = AgentCapability(name="devops", description=description, provider=provider)
    keywords = ["deploy", "ci/cd", "docker", "kubernetes", "pipeline", "github actions", "jenkins", "infrastructure"]
    system_prompt = "You are a DevOps agent. Create CI/CD pipelines, Dockerfiles, deployment scripts, and infrastructure-as-code configurations."

    def __init__(self, provider_manager: ProviderManager | None = None):
        super().__init__(provider_manager)
