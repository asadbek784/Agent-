from enum import Enum, auto
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


class TaskStatus(Enum):
    PENDING = auto()
    RUNNING = auto()
    HALTED = auto()
    COMPLETED = auto()
    FAILED = auto()
    CANCELLED = auto()


class TaskPriority(Enum):
    LOW = 0
    MEDIUM = 1
    HIGH = 2
    CRITICAL = 3


@dataclass
class Task:
    id: str
    query: str
    user_id: str
    chat_id: str
    agent_name: Optional[str] = None
    context: list[dict] = field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    priority: TaskPriority = TaskPriority.MEDIUM
    metadata: dict = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    parent_task_id: Optional[str] = None


@dataclass
class TaskResult:
    task_id: str
    agent_name: str
    success: bool
    output: str
    error: Optional[str] = None
    metadata: dict = field(default_factory=dict)
    provider_used: Optional[str] = None
    duration_ms: Optional[float] = None
    corrections_count: int = 0
