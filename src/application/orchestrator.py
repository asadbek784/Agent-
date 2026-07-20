import uuid
from datetime import datetime
from typing import Optional

from src.domain.task import Task, TaskResult, TaskStatus, TaskPriority
from src.application.swarm_manager import SwarmManager
from src.application.conversation import ConversationManager
from src.infrastructure.checkpoint.checkpoint_manager import CheckpointManager
from src.infrastructure.logging.logger import logger


class Orchestrator:
    def __init__(self, swarm_manager: SwarmManager, conversation_manager: ConversationManager):
        self.swarm_manager = swarm_manager
        self.conversation_manager = conversation_manager
        self.checkpoint_manager = CheckpointManager()
        self.active_tasks: dict[str, Task] = {}
        self._running = True
        self._last_task_id: Optional[str] = None

    async def start(self):
        self._running = True
        logger.info("Orchestrator started")

    async def stop(self):
        self._running = False
        logger.info("Orchestrator stopped")

    async def process_query(self, query: str, user_id: str, chat_id: str, agent_name: Optional[str] = None) -> str:
        if not self._running:
            return "System is not running. Use /start to begin."

        task = Task(
            id=str(uuid.uuid4()),
            query=query,
            user_id=user_id,
            chat_id=chat_id,
            agent_name=agent_name,
            status=TaskStatus.RUNNING,
            priority=TaskPriority.MEDIUM,
        )
        self.active_tasks[task.id] = task
        self._last_task_id = task.id
        logger.info(f"Task {task.id}: {query[:60]}...")

        await self.conversation_manager.save_message(user_id, chat_id, query, "user")

        if agent_name:
            result = await self._process_with_agent(task, agent_name)
        else:
            result = await self._delegate_to_swarm(task)

        if task.status == TaskStatus.HALTED:
            return f"Task {task.id} halted. Use /resume to continue."

        task.status = TaskStatus.COMPLETED if result.success else TaskStatus.FAILED
        task.updated_at = datetime.now()

        if result.success:
            await self.conversation_manager.save_message(
                user_id, chat_id, result.output, "assistant", agent_name=result.agent_name
            )

        self.active_tasks.pop(task.id, None)
        self._last_task_id = None
        return result.output if result.success else f"Error: {result.error}"

    async def _process_with_agent(self, task: Task, agent_name: str) -> TaskResult:
        agent = self.swarm_manager.get_agent(agent_name)
        if not agent:
            return TaskResult(task_id=task.id, agent_name=agent_name, success=False, output="", error=f"Agent '{agent_name}' not found")
        context = await self.conversation_manager.get_context(task.chat_id)
        task.context = context
        return await agent.process(task)

    async def _delegate_to_swarm(self, task: Task) -> TaskResult:
        context = await self.conversation_manager.get_context(task.chat_id)
        task.context = context
        return await self.swarm_manager.delegate(task)

    async def halt_task(self, task_id: Optional[str] = None) -> str:
        tid = task_id or self._last_task_id
        if not tid or tid not in self.active_tasks:
            return "No active task to halt."

        task = self.active_tasks[tid]
        task.status = TaskStatus.HALTED
        task.updated_at = datetime.now()

        checkpoint_data = {
            "task_id": task.id,
            "query": task.query,
            "user_id": task.user_id,
            "chat_id": task.chat_id,
            "agent_name": task.agent_name,
            "status": "HALTED",
            "context": task.context,
            "timestamp": task.updated_at.isoformat(),
        }
        await self.checkpoint_manager.save(task.id, checkpoint_data)
        logger.info(f"Task {tid} halted, checkpoint saved")
        return f"Task {tid} halted and checkpointed."

    async def resume_task(self, task_id: Optional[str] = None) -> str:
        tid = task_id or self._last_task_id
        if not tid:
            checkpoints = await self.checkpoint_manager.list_checkpoints()
            if not checkpoints:
                return "No halted tasks found."
            tid = checkpoints[-1]

        task = self.active_tasks.get(tid)
        if not task:
            checkpoint = await self.checkpoint_manager.load(tid)
            if not checkpoint:
                return f"No checkpoint found for task {tid}."

            task = Task(
                id=checkpoint["task_id"],
                query=checkpoint["query"],
                user_id=checkpoint["user_id"],
                chat_id=checkpoint["chat_id"],
                agent_name=checkpoint.get("agent_name"),
                status=TaskStatus.RUNNING,
                context=checkpoint.get("context", []),
            )
            self.active_tasks[task.id] = task

        task.status = TaskStatus.RUNNING
        task.updated_at = datetime.now()
        logger.info(f"Task {tid} resumed")
        return await self.process_query(task.query, task.user_id, task.chat_id, task.agent_name)

    def get_status(self) -> dict:
        return {
            "running": self._running,
            "active_tasks": len(self.active_tasks),
            "tasks": {k: v.status.name for k, v in self.active_tasks.items()},
        }
