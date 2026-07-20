#!/usr/bin/env python3
import asyncio
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
ENV_PATH = Path(__file__).parent / ".env"
load_dotenv(ENV_PATH)

from src.infrastructure.logging.logger import setup_logger
logger = setup_logger()

logger.info(f"Loading .env from: {ENV_PATH}")
for var in ["TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "GROQ_API_KEY", "CLOUDFLARE_API_KEY", "CLOUDFLARE_ACCOUNT_ID", "COPILOT_API_KEY"]:
    val = os.getenv(var)
    ok = bool(val) and not val.startswith("your_")
    logger.info(f"  {var}: {'✅' if ok else '❌'}")

from src.infrastructure.providers.provider_manager import ProviderManager
from src.application.swarm_manager import SwarmManager
from src.application.conversation import ConversationManager
from src.application.orchestrator import Orchestrator
from src.presentation.telegram_bot import TelegramBot
from src.presentation.cli import CLI
from src.agents import (
    CodeGeneratorAgent, CodeReviewerAgent, DebugAgent, TestAgent,
    DocumenterAgent, SecurityAuditorAgent, ArchitectureAdvisorAgent,
    DevOpsAgent, DataAnalystAgent, UIUXAdvisorAgent, ResearchAgent,
    IntegrationAgent, PerformanceAgent, MetaAgent,
)


def register_all_agents(swarm_manager: SwarmManager, provider_manager: ProviderManager):
    agents = [
        CodeGeneratorAgent(provider_manager), CodeReviewerAgent(provider_manager), DebugAgent(provider_manager),
        TestAgent(provider_manager), DocumenterAgent(provider_manager), SecurityAuditorAgent(provider_manager),
        ArchitectureAdvisorAgent(provider_manager), DevOpsAgent(provider_manager), DataAnalystAgent(provider_manager),
        UIUXAdvisorAgent(provider_manager), ResearchAgent(provider_manager), IntegrationAgent(provider_manager),
        PerformanceAgent(provider_manager), MetaAgent(provider_manager),
    ]
    for agent in agents:
        swarm_manager.register_agent(agent)


async def main():
    provider_manager = ProviderManager()
    swarm_manager = SwarmManager(provider_manager)
    register_all_agents(swarm_manager, provider_manager)
    conversation_manager = ConversationManager()

    orchestrator = Orchestrator(swarm_manager, conversation_manager)

    use_telegram = bool(os.getenv("TELEGRAM_BOT_TOKEN"))
    if use_telegram:
        bot = TelegramBot(orchestrator)
        await bot.run()
    else:
        cli = CLI(orchestrator)
        await cli.run()


if __name__ == "__main__":
    asyncio.run(main())
