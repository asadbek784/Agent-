import aiosqlite
from pathlib import Path
from datetime import datetime
from typing import Optional


class SQLiteStorage:
    def __init__(self, db_path: str = "data/chat_history.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    async def _connect(self):
        conn = await aiosqlite.connect(str(self.db_path))
        conn.row_factory = aiosqlite.Row
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                chat_id TEXT NOT NULL,
                message TEXT NOT NULL,
                role TEXT NOT NULL,
                agent_name TEXT,
                timestamp TEXT NOT NULL,
                metadata TEXT DEFAULT '{}'
            )
        """)
        await conn.commit()
        return conn

    async def save_message(self, user_id: str, chat_id: str, message: str, role: str, agent_name: Optional[str] = None, metadata: Optional[dict] = None) -> int:
        conn = await self._connect()
        try:
            cursor = await conn.execute(
                "INSERT INTO conversations (user_id, chat_id, message, role, agent_name, timestamp, metadata) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (user_id, chat_id, message, role, agent_name, datetime.now().isoformat(), str(metadata or {})),
            )
            await conn.commit()
            return cursor.lastrowid
        finally:
            await conn.close()

    async def get_recent_messages(self, chat_id: str, limit: int = 100) -> list[dict]:
        conn = await self._connect()
        try:
            cursor = await conn.execute(
                "SELECT * FROM conversations WHERE chat_id = ? ORDER BY id DESC LIMIT ?",
                (chat_id, limit),
            )
            rows = await cursor.fetchall()
            return [dict(row) for row in reversed(rows)]
        finally:
            await conn.close()

    async def clear_history(self, chat_id: str) -> int:
        conn = await self._connect()
        try:
            cursor = await conn.execute("DELETE FROM conversations WHERE chat_id = ?", (chat_id,))
            await conn.commit()
            return cursor.rowcount
        finally:
            await conn.close()
