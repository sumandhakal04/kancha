# src/kancha/main.py
import asyncio
from zoneinfo import ZoneInfo

from anthropic import Anthropic
from telegram.error import TelegramError

from kancha.agent.core import CoreAgent
from kancha.capabilities.echo import EchoCapability
from kancha.capabilities.email import EmailCapability
from kancha.capabilities.german import GermanCapability
from kancha.config import load_config
from kancha.german.notes import init_schema as init_german_schema
from kancha.gmail.client import build_gmail_service
from kancha.gmail.delivery_attempts import init_schema as init_delivery_attempts_schema
from kancha.gmail.processed import init_schema as init_gmail_schema
from kancha.scheduler.scheduler import SchedulerService
from kancha.storage.db import get_connection
from kancha.telegram.bot import TelegramInterface


def build_app(env_path: str | None = None):
    config = load_config(env_path)
    anthropic_client = Anthropic(api_key=config.anthropic_api_key)
    echo = EchoCapability(anthropic_client)

    db_conn = get_connection(config.db_path)
    init_gmail_schema(db_conn)
    init_delivery_attempts_schema(db_conn)
    init_german_schema(db_conn)

    gmail_service = build_gmail_service(
        config.gmail_credentials_path, config.gmail_token_path
    )
    email = EmailCapability(
        client=anthropic_client, gmail_service=gmail_service, db_conn=db_conn
    )
    german = GermanCapability(client=anthropic_client, db_conn=db_conn)

    core_agent = CoreAgent(
        capabilities={"echo": echo, "email": email, "german": german},
        channel_routing={
            config.telegram_main_chat_id: "email",
            config.telegram_german_chat_id: "german",
        },
    )
    telegram_interface = TelegramInterface(
        token=config.telegram_bot_token,
        allowed_chat_ids={config.telegram_main_chat_id, config.telegram_german_chat_id},
        core_agent=core_agent,
    )

    async def poll_gmail(context) -> None:
        new_emails = await asyncio.to_thread(email.check_for_new_emails)
        for message_id, text in new_emails:
            try:
                await telegram_interface.send_message(config.telegram_main_chat_id, text)
            except TelegramError:
                gave_up = await asyncio.to_thread(email.record_delivery_failure, message_id)
                if gave_up:
                    await asyncio.to_thread(email.mark_processed, message_id)
                    await telegram_interface.send_message(
                        config.telegram_main_chat_id,
                        f"Gave up delivering the draft for message {message_id} "
                        "after repeated failures — check the logs.",
                    )
                continue
            await asyncio.to_thread(email.mark_processed, message_id)

    telegram_interface.schedule_repeating(poll_gmail, minutes=1, job_id="gmail-poll")

    async def german_daily_push(context) -> None:
        text = await asyncio.to_thread(german.daily_push)
        await telegram_interface.send_message(config.telegram_german_chat_id, text)

    telegram_interface.schedule_daily(
        german_daily_push,
        hour=8,
        minute=0,
        job_id="german-daily-push",
        tzinfo=ZoneInfo("Europe/Berlin"),
    )

    scheduler = SchedulerService()
    return telegram_interface, scheduler


def main() -> None:
    telegram_interface, scheduler = build_app()
    scheduler.start()
    telegram_interface.run()


if __name__ == "__main__":
    main()
