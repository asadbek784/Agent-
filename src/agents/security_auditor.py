from src.domain.agent import ProviderType, AgentCapability
from src.agents.base_agent import BaseAgent
from src.infrastructure.providers.provider_manager import ProviderManager


class SecurityAuditorAgent(BaseAgent):
    name = "security_auditor"
    description = "Performs security vulnerability scanning"
    provider = ProviderType.GROQ
    capability = AgentCapability(name="security_audit", description=description, provider=provider)
    keywords = ["security", "vulnerability", "audit", "cve", "owasp", "secure", "threat", "exploit"]
    system_prompt = "You are a Security Auditor agent. Scan code for OWASP Top 10 vulnerabilities, injection flaws, authentication issues, and insecure configurations."

    def __init__(self, provider_manager: ProviderManager | None = None):
        super().__init__(provider_manager)
