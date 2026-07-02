from unittest.mock import MagicMock, patch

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


def test_build_app_routes_message_end_to_end(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "ANTHROPIC_API_KEY=test-key\n"
        "TELEGRAM_BOT_TOKEN=123456:test-token\n"
        "TELEGRAM_MAIN_CHAT_ID=123456\n"
    )
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_MAIN_CHAT_ID", raising=False)

    fake_message = MagicMock()
    fake_message.content = [MagicMock(text="mocked reply")]
    fake_anthropic_client = MagicMock()
    fake_anthropic_client.messages.create.return_value = fake_message

    with patch("kancha.main.Anthropic", return_value=fake_anthropic_client):
        telegram_interface, _scheduler = build_app(env_path=str(env_file))

    result = telegram_interface._core_agent.handle_message("hi")

    assert result == "mocked reply"
    fake_anthropic_client.messages.create.assert_called_once_with(
        model="claude-sonnet-5",
        max_tokens=256,
        messages=[{"role": "user", "content": "hi"}],
    )
