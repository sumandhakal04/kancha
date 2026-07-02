import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass
class Config:
    anthropic_api_key: str
    telegram_bot_token: str
    telegram_main_chat_id: int
    telegram_german_chat_id: int
    db_path: str
    gmail_credentials_path: str
    gmail_token_path: str


def _require_env(name: str) -> str:
    try:
        return os.environ[name]
    except KeyError as exc:
        raise RuntimeError(f"Missing required env var: {name}") from exc


def _require_env_int(name: str) -> int:
    value = _require_env(name)
    try:
        return int(value)
    except ValueError as exc:
        raise RuntimeError(f"Env var {name} must be an integer, got: {value!r}") from exc


def load_config(env_path: str | None = None) -> Config:
    load_dotenv(env_path)
    return Config(
        anthropic_api_key=_require_env("ANTHROPIC_API_KEY"),
        telegram_bot_token=_require_env("TELEGRAM_BOT_TOKEN"),
        telegram_main_chat_id=_require_env_int("TELEGRAM_MAIN_CHAT_ID"),
        telegram_german_chat_id=_require_env_int("TELEGRAM_GERMAN_CHAT_ID"),
        db_path=os.environ.get("KANCHA_DB_PATH", "kancha.db"),
        gmail_credentials_path=os.environ.get(
            "GMAIL_CREDENTIALS_PATH", "credentials.json"
        ),
        gmail_token_path=os.environ.get("GMAIL_TOKEN_PATH", "token.json"),
    )
