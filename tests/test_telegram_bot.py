import datetime
from unittest.mock import AsyncMock, MagicMock

import pytest

from kancha.telegram.bot import TelegramInterface


class FakeCoreAgent:
    def __init__(self):
        self.received = None
        self.received_chat_id = None

    def handle_message(self, message: str, chat_id: int) -> str:
        self.received = message
        self.received_chat_id = chat_id
        return "reply-" + message


@pytest.mark.asyncio
async def test_on_message_replies_for_allowed_chat():
    core_agent = FakeCoreAgent()
    interface = TelegramInterface(
        token="test-token", allowed_chat_ids={123}, core_agent=core_agent
    )
    update = MagicMock()
    update.effective_chat.id = 123
    update.message.text = "hello"
    update.message.reply_text = AsyncMock()

    await interface._on_message(update, MagicMock())

    update.message.reply_text.assert_awaited_once_with("reply-hello")
    assert core_agent.received == "hello"
    assert core_agent.received_chat_id == 123


@pytest.mark.asyncio
async def test_on_message_ignores_other_chat():
    core_agent = FakeCoreAgent()
    interface = TelegramInterface(
        token="test-token", allowed_chat_ids={123}, core_agent=core_agent
    )
    update = MagicMock()
    update.effective_chat.id = 999
    update.message.reply_text = AsyncMock()

    await interface._on_message(update, MagicMock())

    update.message.reply_text.assert_not_awaited()
    assert core_agent.received is None


@pytest.mark.asyncio
async def test_on_message_routes_second_allowed_chat():
    core_agent = FakeCoreAgent()
    interface = TelegramInterface(
        token="test-token", allowed_chat_ids={123, 456}, core_agent=core_agent
    )
    update = MagicMock()
    update.effective_chat.id = 456
    update.message.text = "hallo"
    update.message.reply_text = AsyncMock()

    await interface._on_message(update, MagicMock())

    update.message.reply_text.assert_awaited_once_with("reply-hallo")
    assert core_agent.received_chat_id == 456


@pytest.mark.asyncio
async def test_send_message_sends_to_given_chat_id():
    core_agent = FakeCoreAgent()
    interface = TelegramInterface(
        token="test-token", allowed_chat_ids={123}, core_agent=core_agent
    )

    mock_app = MagicMock()
    mock_app.bot.send_message = AsyncMock()
    interface._app = mock_app

    await interface.send_message(456, "hello proactively")

    mock_app.bot.send_message.assert_awaited_once_with(
        chat_id=456, text="hello proactively"
    )


def test_schedule_repeating_registers_job_queue_job():
    core_agent = FakeCoreAgent()
    interface = TelegramInterface(
        token="test-token", allowed_chat_ids={123}, core_agent=core_agent
    )

    mock_app = MagicMock()
    mock_app.job_queue.run_repeating = MagicMock()
    interface._app = mock_app

    async def callback(context):
        pass

    interface.schedule_repeating(callback, minutes=15, job_id="test-job")

    mock_app.job_queue.run_repeating.assert_called_once_with(
        callback, interval=900, first=0, name="test-job"
    )


def test_schedule_daily_registers_job_queue_job():
    core_agent = FakeCoreAgent()
    interface = TelegramInterface(
        token="test-token", allowed_chat_ids={123}, core_agent=core_agent
    )

    mock_app = MagicMock()
    mock_app.job_queue.run_daily = MagicMock()
    interface._app = mock_app

    async def callback(context):
        pass

    interface.schedule_daily(callback, hour=8, minute=0, job_id="daily-job")

    mock_app.job_queue.run_daily.assert_called_once_with(
        callback, time=datetime.time(hour=8, minute=0), name="daily-job"
    )


def test_schedule_daily_passes_through_tzinfo():
    from zoneinfo import ZoneInfo

    core_agent = FakeCoreAgent()
    interface = TelegramInterface(
        token="test-token", allowed_chat_ids={123}, core_agent=core_agent
    )

    mock_app = MagicMock()
    mock_app.job_queue.run_daily = MagicMock()
    interface._app = mock_app

    async def callback(context):
        pass

    tz = ZoneInfo("Europe/Berlin")
    interface.schedule_daily(callback, hour=8, minute=0, job_id="daily-job", tzinfo=tz)

    mock_app.job_queue.run_daily.assert_called_once_with(
        callback, time=datetime.time(hour=8, minute=0, tzinfo=tz), name="daily-job"
    )
