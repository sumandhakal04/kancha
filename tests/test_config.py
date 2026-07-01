from kancha.config import load_config


def test_load_config_reads_env_vars(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "ANTHROPIC_API_KEY=test-key\n"
        "TELEGRAM_BOT_TOKEN=test-token\n"
        "TELEGRAM_MAIN_CHAT_ID=123456\n"
    )
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_MAIN_CHAT_ID", raising=False)

    config = load_config(str(env_file))

    assert config.anthropic_api_key == "test-key"
    assert config.telegram_bot_token == "test-token"
    assert config.telegram_main_chat_id == 123456
    assert config.db_path == "kancha.db"
