import asyncio
import datetime

from telegram import Update
from telegram.ext import Application, ContextTypes, MessageHandler, filters


class TelegramInterface:
    def __init__(self, token: str, allowed_chat_ids: set[int], core_agent):
        self._allowed_chat_ids = allowed_chat_ids
        self._core_agent = core_agent
        self._app = Application.builder().token(token).build()
        self._app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self._on_message))

    async def _on_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if update.effective_chat is None or update.effective_chat.id not in self._allowed_chat_ids:
            return
        reply = await asyncio.to_thread(
            self._core_agent.handle_message, update.message.text, update.effective_chat.id
        )
        await update.message.reply_text(reply)

    async def send_message(self, chat_id: int, text: str) -> None:
        await self._app.bot.send_message(chat_id=chat_id, text=text)

    def schedule_repeating(self, callback, minutes: int, job_id: str) -> None:
        self._app.job_queue.run_repeating(
            callback, interval=minutes * 60, first=0, name=job_id
        )

    def schedule_daily(self, callback, hour: int, minute: int, job_id: str, tzinfo=None) -> None:
        self._app.job_queue.run_daily(
            callback, time=datetime.time(hour=hour, minute=minute, tzinfo=tzinfo), name=job_id
        )

    def run(self) -> None:
        self._app.run_polling()
