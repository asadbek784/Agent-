import json
import asyncio
from pathlib import Path
from typing import Optional


class CheckpointManager:
    def __init__(self, checkpoint_dir: str = "workspace/checkpoints"):
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)

    def _save_sync(self, filepath: Path, state: dict):
        with open(filepath, "w") as f:
            f.write(json.dumps(state, indent=2, default=str))

    def _load_sync(self, filepath: Path) -> dict:
        with open(filepath, "r") as f:
            return json.loads(f.read())

    async def save(self, task_id: str, state: dict) -> Path:
        filepath = self.checkpoint_dir / f"{task_id}.json"
        await asyncio.to_thread(self._save_sync, filepath, state)
        return filepath

    async def load(self, task_id: str) -> Optional[dict]:
        filepath = self.checkpoint_dir / f"{task_id}.json"
        if not filepath.exists():
            return None
        return await asyncio.to_thread(self._load_sync, filepath)

    async def delete(self, task_id: str) -> bool:
        filepath = self.checkpoint_dir / f"{task_id}.json"
        if filepath.exists():
            filepath.unlink()
            return True
        return False

    async def list_checkpoints(self) -> list[str]:
        return [p.stem for p in self.checkpoint_dir.glob("*.json")]
