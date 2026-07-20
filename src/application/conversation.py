from typing import Optional

from src.infrastructure.storage.sqlite_storage import SQLiteStorage
from src.infrastructure.storage.file_storage import FileStorage
from src.infrastructure.logging.logger import logger


CONTEXT_LIMIT = 100


class ConversationManager:
    def __init__(self):
        self.primary = SQLiteStorage()
        self.fallback = FileStorage()
        self._use_fallback = False

    async def save_message(self, user_id: str, chat_id: str, message: str, role: str, agent_name: Optional[str] = None, metadata: Optional[dict] = None):
        try:
            if self._use_fallback:
                await self.fallback.save_message(user_id, chat_id, message, role, agent_name, metadata)
            else:
                await self.primary.save_message(user_id, chat_id, message, role, agent_name, metadata)
        except Exception as e:
            logger.warning(f"Primary storage failed, switching to fallback: {e}")
            self._use_fallback = True
            await self.fallback.save_message(user_id, chat_id, message, role, agent_name, metadata)

    async def get_context(self, chat_id: str, limit: int = CONTEXT_LIMIT) -> list[dict]:
        try:
            if self._use_fallback:
                messages = await self.fallback.get_recent_messages(chat_id, limit)
            else:
                messages = await self.primary.get_recent_messages(chat_id, limit)
        except Exception as e:
            logger.error(f"Failed to load context: {e}")
            return []

        return [
            {"role": m["role"], "content": m["message"]}
            for m in messages
        ]

    async def clear_history(self, chat_id: str) -> int:
        try:
            if self._use_fallback:
                return await self.fallback.clear_history(chat_id)
            return await self.primary.clear_history(chat_id)
        except Exception as e:
            logger.error(f"Failed to clear history: {e}")
            return 0
