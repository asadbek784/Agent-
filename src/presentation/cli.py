import asyncio
from src.application.orchestrator import Orchestrator
from src.infrastructure.logging.logger import logger


class CLI:
    def __init__(self, orchestrator: Orchestrator):
        self.orchestrator = orchestrator

    async def run(self):
        print("TYNEX Agent Swarm CLI")
        print("Type '/help' for commands, '/quit' to exit.\n")
        await self.orchestrator.start()
        while True:
            try:
                line = await asyncio.get_event_loop().run_in_executor(None, input, "> ")
                line = line.strip()
                if not line:
                    continue
                if line == "/quit":
                    break
                if line == "/help":
                    print("Commands: /ask <query>, /agent <name> <query>, /status, /stop, /resume, /history, /clear, /quit")
                    continue
                if line == "/status":
                    print(self.orchestrator.get_status())
                    continue

                if line.startswith("/agent "):
                    parts = line.split(maxsplit=2)
                    if len(parts) < 3:
                        print("Usage: /agent <name> <query>")
                        continue
                    result = await self.orchestrator.process_query(parts[2], "cli_user", "cli", agent_name=parts[1])
                elif line.startswith("/"):
                    print("Unknown command")
                    continue
                else:
                    result = await self.orchestrator.process_query(line, "cli_user", "cli")
                print(result)
            except KeyboardInterrupt:
                break
            except Exception as e:
                logger.error(f"CLI error: {e}")
                print(f"Error: {e}")
        await self.orchestrator.stop()
