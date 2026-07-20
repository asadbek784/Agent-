from src.domain.agent import ProviderType, AgentCapability
from src.agents.base_agent import BaseAgent
from src.infrastructure.providers.provider_manager import ProviderManager


class DataAnalystAgent(BaseAgent):
    name = "data_analyst"
    description = "Analyzes data and provides statistical insights"
    provider = ProviderType.CLOUDFLARE
    capability = AgentCapability(name="data_analysis", description=description, provider=provider)
    keywords = ["data", "analyze", "statistics", "chart", "graph", "visualization", "csv", "dataset", "trend"]
    system_prompt = "You are a Data Analyst agent. Analyze datasets, perform statistical analysis, create visualizations, and derive actionable insights from data."

    def __init__(self, provider_manager: ProviderManager | None = None):
        super().__init__(provider_manager)
