import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass
class Config:
    anthropic_api_key: str
    telegram_bot_token: str
    telegram_main_chat_id: int
    db_path: str


def load_config(env_path: str | None = None) -> Config:
    load_dotenv(env_path)
    return Config(
        anthropic_api_key=os.environ["ANTHROPIC_API_KEY"],
        telegram_bot_token=os.environ["TELEGRAM_BOT_TOKEN"],
        telegram_main_chat_id=int(os.environ["TELEGRAM_MAIN_CHAT_ID"]),
        db_path=os.environ.get("KANCHA_DB_PATH", "kancha.db"),
    )
