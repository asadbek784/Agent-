import asyncio
from pathlib import Path
from typing import Optional

MAX_FILE_SIZE = 10 * 1024 * 1024


class WorkspaceError(Exception):
    pass


class WorkspaceManager:
    def __init__(self, base_path: str = "workspace"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def _resolve_path(self, agent_name: str, filename: str) -> Path:
        resolved = (self.base_path / agent_name / filename).resolve()
        if not str(resolved).startswith(str(self.base_path.resolve())):
            raise WorkspaceError("Path traversal denied")
        resolved.parent.mkdir(parents=True, exist_ok=True)
        return resolved

    async def write(self, agent_name: str, filename: str, content: str) -> Path:
        filepath = self._resolve_path(agent_name, filename)
        if len(content.encode()) > MAX_FILE_SIZE:
            raise WorkspaceError("File exceeds 10MB limit")

        def _write():
            with open(filepath, "w") as f:
                f.write(content)

        await asyncio.to_thread(_write)
        return filepath

    async def read(self, agent_name: str, filename: str) -> str:
        filepath = self._resolve_path(agent_name, filename)
        if not filepath.exists():
            raise WorkspaceError(f"File not found: {filename}")

        def _read():
            with open(filepath, "r") as f:
                return f.read()

        return await asyncio.to_thread(_read)

    async def delete(self, agent_name: str, filename: str) -> bool:
        filepath = self._resolve_path(agent_name, filename)
        if filepath.exists():
            filepath.unlink()
            return True
        return False

    async def list_files(self, agent_name: Optional[str] = None) -> list[Path]:
        search_path = self.base_path / agent_name if agent_name else self.base_path
        if not search_path.exists():
            return []
        return [p for p in search_path.rglob("*") if p.is_file()]
