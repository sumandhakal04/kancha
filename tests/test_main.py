from kancha.main import build_app


def test_build_app_wires_dependencies(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "ANTHROPIC_API_KEY=test-key\n"
        "TELEGRAM_BOT_TOKEN=123456:test-token\n"
        "TELEGRAM_MAIN_CHAT_ID=123456\n"
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_MAIN_CHAT_ID", raising=False)

    telegram_interface, scheduler = build_app(env_path=str(env_file))

    assert telegram_interface is not None
    assert scheduler is not None
