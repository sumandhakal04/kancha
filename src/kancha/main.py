from anthropic import Anthropic

from kancha.agent.core import CoreAgent
from kancha.capabilities.echo import EchoCapability
from kancha.config import load_config
from kancha.scheduler.scheduler import SchedulerService
from kancha.telegram.bot import TelegramInterface


def build_app(env_path: str | None = None):
    config = load_config(env_path)
    anthropic_client = Anthropic(api_key=config.anthropic_api_key)
    echo = EchoCapability(anthropic_client)
    core_agent = CoreAgent(capabilities={"echo": echo}, default_capability="echo")
    telegram_interface = TelegramInterface(
        token=config.telegram_bot_token,
        allowed_chat_id=config.telegram_main_chat_id,
        core_agent=core_agent,
    )
    scheduler = SchedulerService()
    return telegram_interface, scheduler


def main() -> None:
    telegram_interface, scheduler = build_app()
    scheduler.start()
    telegram_interface.run()


if __name__ == "__main__":
    main()
