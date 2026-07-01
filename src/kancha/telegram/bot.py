from telegram import Update
from telegram.ext import Application, ContextTypes, MessageHandler, filters


class TelegramInterface:
    def __init__(self, token: str, allowed_chat_id: int, core_agent):
        self._allowed_chat_id = allowed_chat_id
        self._core_agent = core_agent
        self._app = Application.builder().token(token).build()
        self._app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self._on_message))

    async def _on_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if update.effective_chat is None or update.effective_chat.id != self._allowed_chat_id:
            return
        reply = self._core_agent.handle_message(update.message.text)
        await update.message.reply_text(reply)

    def run(self) -> None:
        self._app.run_polling()
