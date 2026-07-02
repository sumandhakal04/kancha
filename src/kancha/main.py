import asyncio

from anthropic import Anthropic

from kancha.agent.core import CoreAgent
from kancha.capabilities.echo import EchoCapability
from kancha.capabilities.email import EmailCapability
from kancha.config import load_config
from kancha.gmail.client import build_gmail_service
from kancha.gmail.processed import init_schema
from kancha.scheduler.scheduler import SchedulerService
from kancha.storage.db import get_connection
from kancha.telegram.bot import TelegramInterface


def build_app(env_path: str | None = None):
    config = load_config(env_path)
    anthropic_client = Anthropic(api_key=config.anthropic_api_key)
    echo = EchoCapability(anthropic_client)

    db_conn = get_connection(config.db_path)
    init_schema(db_conn)
    gmail_service = build_gmail_service(
        config.gmail_credentials_path, config.gmail_token_path
    )
    email = EmailCapability(
        client=anthropic_client, gmail_service=gmail_service, db_conn=db_conn
    )

    core_agent = CoreAgent(
        capabilities={"echo": echo, "email": email},
        default_capability="email",
    )
    telegram_interface = TelegramInterface(
        token=config.telegram_bot_token,
        allowed_chat_id=config.telegram_main_chat_id,
        core_agent=core_agent,
    )

    async def poll_gmail(context) -> None:
        messages = await asyncio.to_thread(email.check_for_new_emails)
        for text in messages:
            await telegram_interface.send_message(text)

    telegram_interface.schedule_repeating(poll_gmail, minutes=15, job_id="gmail-poll")

    scheduler = SchedulerService()
    return telegram_interface, scheduler


def main() -> None:
    telegram_interface, scheduler = build_app()
    scheduler.start()
    telegram_interface.run()


if __name__ == "__main__":
    main()
