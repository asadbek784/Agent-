import os
import sys

# Python 3.14 compatibility: Updater.__slots__ is missing __polling_cleanup_cb
if sys.version_info >= (3, 14):
    import telegram.ext._updater as _updater_mod
    import telegram.ext._applicationbuilder as _appbuilder_mod

    class _FixedUpdater(_updater_mod.Updater):
        __slots__ = ('__dict__',)

    # Replace Updater reference in ApplicationBuilder's namespace
    import telegram.ext._applicationbuilder as _ab
    # The module has: from telegram.ext._updater import Updater -> now override it
    _ab.Updater = _FixedUpdater

import asyncio

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

from src.application.orchestrator import Orchestrator
from src.infrastructure.logging.logger import logger

ALLOWED_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


class TelegramBot:
    def __init__(self, orchestrator: Orchestrator):
        self.orchestrator = orchestrator
        self.token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.app = Application.builder().token(self.token).build() if self.token else None

    async def _check_access(self, update: Update) -> bool:
        if ALLOWED_CHAT_ID and str(update.effective_chat.id) != ALLOWED_CHAT_ID:
            await update.message.reply_text("Access denied.")
            return False
        return True

    async def _reply(self, update: Update, text: str):
        for i in range(0, len(text), 4096):
            await update.message.reply_text(text[i:i + 4096])

    async def start_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not await self._check_access(update):
            return
        await self.orchestrator.start()
        await update.message.reply_text("TYNEX Agent Swarm started. Use /help for commands.")

    async def help_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not await self._check_access(update):
            return
        text = (
            "/start - Start swarm\n"
            "/ask <query> - Ask a question\n"
            "/agent <name> <query> - Direct to specific agent\n"
            "/status - Swarm status\n"
            "/stop - Stop current task\n"
            "/resume - Resume halted task\n"
            "/history - View chat history\n"
            "/clear - Clear chat history\n"
            "/help - Show this help\n\n"
            "Agents: code_generator, code_reviewer, debug_agent, test_agent, documenter, security_auditor, architecture_advisor, devops, data_analyst, ui_ux_advisor, research_agent, integration_agent, performance_agent, meta_agent"
        )
        await update.message.reply_text(text)

    async def ask_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not await self._check_access(update):
            return
        query = " ".join(context.args) if context.args else ""
        if not query:
            await update.message.reply_text("Usage: /ask <query>")
            return
        logger.info(f"ask_cmd: {query[:80]} from {update.effective_user.id}")
        status_msg = await update.message.reply_text("⏳ Ishlanmoqda...")
        try:
            result = await self.orchestrator.process_query(
                query, str(update.effective_user.id), str(update.effective_chat.id)
            )
            await self._reply(update, result)
            logger.info(f"ask_cmd done: replied {len(result)} chars")
        except Exception as e:
            logger.error(f"ask_cmd error: {e}")
            await status_msg.edit_text(f"Xatolik: {str(e)[:200]}")

    async def agent_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not await self._check_access(update):
            return
        if len(context.args) < 2:
            await update.message.reply_text("Usage: /agent <name> <query>")
            return
        agent_name = context.args[0]
        query = " ".join(context.args[1:])
        logger.info(f"agent_cmd: {agent_name} <- {query[:60]} from {update.effective_user.id}")
        status_msg = await update.message.reply_text(f"⏳ {agent_name} ishlanmoqda...")
        try:
            result = await self.orchestrator.process_query(
                query, str(update.effective_user.id), str(update.effective_chat.id), agent_name
            )
            await self._reply(update, result)
            logger.info(f"agent_cmd done: {agent_name}")
        except Exception as e:
            logger.error(f"agent_cmd error: {e}")
            await status_msg.edit_text(f"Xatolik: {str(e)[:200]}")

    async def status_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not await self._check_access(update):
            return
        status = self.orchestrator.get_status()
        lines = [
            f"Running: {'Yes' if status['running'] else 'No'}",
            f"Active tasks: {status['active_tasks']}",
        ]
        for tid, state in status.get("tasks", {}).items():
            lines.append(f"  {tid[:8]}: {state}")
        await update.message.reply_text("\n".join(lines))

    async def stop_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not await self._check_access(update):
            return
        msg = await self.orchestrator.halt_task()
        await update.message.reply_text(msg)

    async def resume_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not await self._check_access(update):
            return
        task_id = context.args[0] if context.args else None
        msg = await self.orchestrator.resume_task(task_id)
        await self._reply(update, msg)

    async def history_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not await self._check_access(update):
            return
        try:
            messages = await self.orchestrator.conversation_manager.get_context(
                str(update.effective_chat.id), limit=20
            )
            if not messages:
                await update.message.reply_text("No history found.")
                return
            lines = []
            for m in messages:
                role = m.get("role", "?")
                content = m.get("content", "")[:100]
                lines.append(f"{role}: {content}")
            await self._reply(update, "\n".join(lines))
        except Exception as e:
            logger.error(f"history_cmd error: {e}")
            await update.message.reply_text("Error loading history.")

    async def clear_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not await self._check_access(update):
            return
        try:
            deleted = await self.orchestrator.conversation_manager.clear_history(
                str(update.effective_chat.id)
            )
            await update.message.reply_text(f"Deleted {deleted} messages.")
        except Exception as e:
            logger.error(f"clear_cmd error: {e}")
            await update.message.reply_text("Error clearing history.")

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            if not await self._check_access(update):
                return
            text = update.message.text
            chat_id = str(update.effective_chat.id)
            user_id = str(update.effective_user.id)
            logger.info(f"handle_message: \"{text[:80]}\" from {user_id} in {chat_id}")
            try:
                status_msg = await update.message.reply_text("⏳ Ishlanmoqda...")
                logger.info("status_msg sent OK")
            except Exception as e:
                logger.error(f"Failed to send status message: {e}")
                status_msg = None
            try:
                result = await self.orchestrator.process_query(text, user_id, chat_id)
                logger.info(f"process_query returned {len(result)} chars")
                await self._reply(update, result)
                logger.info("reply sent OK")
            except Exception as e:
                logger.error(f"process_query/reply error: {e}", exc_info=True)
                if status_msg:
                    try:
                        await status_msg.edit_text(f"Xatolik: {str(e)[:200]}")
                    except Exception as e2:
                        logger.error(f"Failed to edit status_msg: {e2}")
                        await update.message.reply_text(f"Xatolik: {str(e)[:200]}")
        except Exception as e:
            logger.error(f"handle_message UNHANDLED: {e}", exc_info=True)

    def register_handlers(self):
        if not self.app:
            return
        self.app.add_handler(CommandHandler("start", self.start_cmd))
        self.app.add_handler(CommandHandler("help", self.help_cmd))
        self.app.add_handler(CommandHandler("ask", self.ask_cmd))
        self.app.add_handler(CommandHandler("agent", self.agent_cmd))
        self.app.add_handler(CommandHandler("status", self.status_cmd))
        self.app.add_handler(CommandHandler("stop", self.stop_cmd))
        self.app.add_handler(CommandHandler("resume", self.resume_cmd))
        self.app.add_handler(CommandHandler("history", self.history_cmd))
        self.app.add_handler(CommandHandler("clear", self.clear_cmd))
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))

    async def run(self):
        if not self.app:
            logger.warning("Telegram token not configured, skipping bot")
            return
        self.register_handlers()
        logger.info("Starting Telegram bot...")
        async with self.app:
            await self.app.updater.start_polling()
            logger.info("Telegram bot is running")
            # Keep alive — polling runs as background task
            await asyncio.Event().wait()
