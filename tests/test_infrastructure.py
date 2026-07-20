import pytest
import pytest_asyncio
import tempfile
from pathlib import Path

from src.infrastructure.storage.sqlite_storage import SQLiteStorage
from src.infrastructure.storage.file_storage import FileStorage
from src.infrastructure.file_io.workspace_manager import WorkspaceManager, WorkspaceError
from src.infrastructure.checkpoint.checkpoint_manager import CheckpointManager


@pytest_asyncio.fixture
async def sqlite_storage():
    db = Path(tempfile.mktemp(suffix=".db"))
    s = SQLiteStorage(str(db))
    yield s
    if db.exists():
        db.unlink()


@pytest_asyncio.fixture
async def json_storage():
    f = Path(tempfile.mktemp(suffix=".json"))
    s = FileStorage(str(f))
    yield s
    if f.exists():
        f.unlink()


@pytest.mark.asyncio
class TestSQLiteStorage:
    async def test_save_and_get_context(self, sqlite_storage):
        await sqlite_storage.save_message("u1", "c1", "hello", "user")
        await sqlite_storage.save_message("u1", "c1", "hi there", "assistant", "test_agent")
        ctx = await sqlite_storage.get_recent_messages("c1", limit=10)
        assert len(ctx) == 2
        assert ctx[0]["role"] == "user"
        assert ctx[0]["message"] == "hello"
        assert ctx[1]["role"] == "assistant"
        assert ctx[1]["agent_name"] == "test_agent"

    async def test_clear_history(self, sqlite_storage):
        await sqlite_storage.save_message("u1", "c1", "msg1", "user")
        await sqlite_storage.save_message("u1", "c1", "msg2", "user")
        deleted = await sqlite_storage.clear_history("c1")
        assert deleted == 2
        ctx = await sqlite_storage.get_recent_messages("c1")
        assert len(ctx) == 0

    async def test_context_limit(self, sqlite_storage):
        for i in range(10):
            await sqlite_storage.save_message("u1", "c1", f"msg{i}", "user")
        ctx = await sqlite_storage.get_recent_messages("c1", limit=3)
        assert len(ctx) == 3

    async def test_multiple_chats(self, sqlite_storage):
        await sqlite_storage.save_message("u1", "c1", "chat1", "user")
        await sqlite_storage.save_message("u2", "c2", "chat2", "user")
        ctx1 = await sqlite_storage.get_recent_messages("c1")
        ctx2 = await sqlite_storage.get_recent_messages("c2")
        assert len(ctx1) == 1
        assert len(ctx2) == 1


@pytest.mark.asyncio
class TestFileStorage:
    async def test_save_and_get(self, json_storage):
        await json_storage.save_message("u1", "c1", "hello", "user")
        ctx = await json_storage.get_recent_messages("c1")
        assert len(ctx) == 1
        assert ctx[0]["message"] == "hello"

    async def test_clear(self, json_storage):
        await json_storage.save_message("u1", "c1", "msg1", "user")
        await json_storage.save_message("u1", "c1", "msg2", "user")
        deleted = await json_storage.clear_history("c1")
        assert deleted == 2


@pytest.mark.asyncio
class TestWorkspaceManager:
    async def test_write_and_read(self):
        wm = WorkspaceManager(base_path=tempfile.mktemp())
        path = await wm.write("test_agent", "test.txt", "hello world")
        assert "test_agent" in str(path)
        content = await wm.read("test_agent", "test.txt")
        assert content == "hello world"
        files = await wm.list_files("test_agent")
        assert len(files) == 1
        await wm.delete("test_agent", "test.txt")
        files = await wm.list_files("test_agent")
        assert len(files) == 0

    async def test_file_not_found(self):
        wm = WorkspaceManager(base_path=tempfile.mktemp())
        with pytest.raises(WorkspaceError, match="not found"):
            await wm.read("test_agent", "nonexistent.txt")

    async def test_path_traversal_denied(self):
        wm = WorkspaceManager(base_path=tempfile.mktemp())
        with pytest.raises(WorkspaceError, match="Path traversal"):
            await wm.write("test_agent", "../../etc/passwd", "evil")


@pytest.mark.asyncio
class TestCheckpointManager:
    async def test_save_and_load(self):
        cm = CheckpointManager(checkpoint_dir=tempfile.mktemp())
        state = {"task_id": "t1", "status": "HALTED", "data": [1, 2, 3]}
        path = await cm.save("t1", state)
        assert path.exists()
        loaded = await cm.load("t1")
        assert loaded["task_id"] == "t1"
        assert loaded["status"] == "HALTED"

    async def test_load_nonexistent(self):
        cm = CheckpointManager(checkpoint_dir=tempfile.mktemp())
        loaded = await cm.load("nonexistent")
        assert loaded is None

    async def test_delete(self):
        cm = CheckpointManager(checkpoint_dir=tempfile.mktemp())
        await cm.save("t1", {"key": "value"})
        assert await cm.delete("t1")
        assert not await cm.delete("t1")

    async def test_list_checkpoints(self):
        cm = CheckpointManager(checkpoint_dir=tempfile.mktemp())
        await cm.save("t1", {})
        await cm.save("t2", {})
        checkpoints = await cm.list_checkpoints()
        assert sorted(checkpoints) == ["t1", "t2"]
