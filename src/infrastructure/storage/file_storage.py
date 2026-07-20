import json
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Optional


class FileStorage:
    def __init__(self, file_path: str = "data/chat_history.json"):
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def _load_sync(self) -> list[dict]:
        if not self.file_path.exists():
            return []
        with open(self.file_path, "r") as f:
            return json.loads(f.read())

    def _save_sync(self, data: list[dict]):
        with open(self.file_path, "w") as f:
            f.write(json.dumps(data, indent=2, default=str))

    async def _load(self) -> list[dict]:
        return await asyncio.to_thread(self._load_sync)

    async def _save(self, data: list[dict]):
        await asyncio.to_thread(self._save_sync, data)

    async def save_message(self, user_id: str, chat_id: str, message: str, role: str, agent_name: Optional[str] = None, metadata: Optional[dict] = None) -> int:
        data = await self._load()
        entry = {
            "id": len(data) + 1,
            "user_id": user_id,
            "chat_id": chat_id,
            "message": message,
            "role": role,
            "agent_name": agent_name,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {},
        }
        data.append(entry)
        await self._save(data)
        return entry["id"]

    async def get_recent_messages(self, chat_id: str, limit: int = 100) -> list[dict]:
        data = await self._load()
        filtered = [m for m in data if m["chat_id"] == chat_id]
        return filtered[-limit:]

    async def clear_history(self, chat_id: str) -> int:
        data = await self._load()
        original = len(data)
        data = [m for m in data if m["chat_id"] != chat_id]
        await self._save(data)
        return original - len(data)
