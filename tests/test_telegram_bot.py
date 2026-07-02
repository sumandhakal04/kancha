from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from kancha.telegram.bot import TelegramInterface


class FakeCoreAgent:
    def __init__(self):
        self.received = None

    def handle_message(self, message: str) -> str:
        self.received = message
        return "reply-" + message


@pytest.mark.asyncio
async def test_on_message_replies_for_allowed_chat():
    core_agent = FakeCoreAgent()
    interface = TelegramInterface(token="test-token", allowed_chat_id=123, core_agent=core_agent)
    update = MagicMock()
    update.effective_chat.id = 123
    update.message.text = "hello"
    update.message.reply_text = AsyncMock()

    await interface._on_message(update, MagicMock())

    update.message.reply_text.assert_awaited_once_with("reply-hello")
    assert core_agent.received == "hello"


@pytest.mark.asyncio
async def test_on_message_ignores_other_chat():
    core_agent = FakeCoreAgent()
    interface = TelegramInterface(token="test-token", allowed_chat_id=123, core_agent=core_agent)
    update = MagicMock()
    update.effective_chat.id = 999
    update.message.reply_text = AsyncMock()

    await interface._on_message(update, MagicMock())

    update.message.reply_text.assert_not_awaited()
    assert core_agent.received is None


@pytest.mark.asyncio
async def test_send_message_sends_to_allowed_chat_id():
    core_agent = FakeCoreAgent()
    interface = TelegramInterface(token="test-token", allowed_chat_id=123, core_agent=core_agent)

    mock_app = MagicMock()
    mock_app.bot.send_message = AsyncMock()
    interface._app = mock_app

    await interface.send_message("hello proactively")

    mock_app.bot.send_message.assert_awaited_once_with(
        chat_id=123, text="hello proactively"
    )


def test_schedule_repeating_registers_job_queue_job():
    core_agent = FakeCoreAgent()
    interface = TelegramInterface(token="test-token", allowed_chat_id=123, core_agent=core_agent)

    mock_app = MagicMock()
    mock_app.job_queue.run_repeating = MagicMock()
    interface._app = mock_app

    async def callback(context):
        pass

    interface.schedule_repeating(callback, minutes=15, job_id="test-job")

    mock_app.job_queue.run_repeating.assert_called_once_with(
        callback, interval=900, first=0, name="test-job"
    )
