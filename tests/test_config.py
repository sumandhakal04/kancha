import pytest

from kancha.config import load_config


def test_load_config_reads_env_vars(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "ANTHROPIC_API_KEY=test-key\n"
        "TELEGRAM_BOT_TOKEN=test-token\n"
        "TELEGRAM_MAIN_CHAT_ID=123456\n"
        "TELEGRAM_GERMAN_CHAT_ID=654321\n"
    )
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_MAIN_CHAT_ID", raising=False)
    monkeypatch.delenv("TELEGRAM_GERMAN_CHAT_ID", raising=False)

    config = load_config(str(env_file))

    assert config.anthropic_api_key == "test-key"
    assert config.telegram_bot_token == "test-token"
    assert config.telegram_main_chat_id == 123456
    assert config.telegram_german_chat_id == 654321
    assert config.db_path == "kancha.db"


def test_load_config_raises_on_missing_var(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text("TELEGRAM_BOT_TOKEN=test-token\nTELEGRAM_MAIN_CHAT_ID=123456\n")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_MAIN_CHAT_ID", raising=False)

    with pytest.raises(RuntimeError, match="Missing required env var: ANTHROPIC_API_KEY"):
        load_config(str(env_file))


def test_load_config_raises_on_non_integer_chat_id(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "ANTHROPIC_API_KEY=test-key\n"
        "TELEGRAM_BOT_TOKEN=test-token\n"
        "TELEGRAM_MAIN_CHAT_ID=not-a-number\n"
    )
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_MAIN_CHAT_ID", raising=False)

    with pytest.raises(RuntimeError, match="TELEGRAM_MAIN_CHAT_ID must be an integer"):
        load_config(str(env_file))


def test_load_config_defaults_gmail_paths(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "ANTHROPIC_API_KEY=test-key\n"
        "TELEGRAM_BOT_TOKEN=test-token\n"
        "TELEGRAM_MAIN_CHAT_ID=123456\n"
        "TELEGRAM_GERMAN_CHAT_ID=654321\n"
    )
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_MAIN_CHAT_ID", raising=False)
    monkeypatch.delenv("TELEGRAM_GERMAN_CHAT_ID", raising=False)
    monkeypatch.delenv("GMAIL_CREDENTIALS_PATH", raising=False)
    monkeypatch.delenv("GMAIL_TOKEN_PATH", raising=False)

    config = load_config(str(env_file))

    assert config.gmail_credentials_path == "credentials.json"
    assert config.gmail_token_path == "token.json"
