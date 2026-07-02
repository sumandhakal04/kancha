from unittest.mock import MagicMock, patch

from kancha.main import build_app


def test_build_app_wires_dependencies(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "ANTHROPIC_API_KEY=test-key\n"
        "TELEGRAM_BOT_TOKEN=123456:test-token\n"
        "TELEGRAM_MAIN_CHAT_ID=123456\n"
        "TELEGRAM_GERMAN_CHAT_ID=654321\n"
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_MAIN_CHAT_ID", raising=False)
    monkeypatch.delenv("TELEGRAM_GERMAN_CHAT_ID", raising=False)

    with patch("kancha.main.build_gmail_service", return_value=MagicMock()):
        telegram_interface, scheduler = build_app(env_path=str(env_file))

    assert telegram_interface is not None
    assert scheduler is not None


def test_build_app_routes_main_channel_to_email(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "ANTHROPIC_API_KEY=test-key\n"
        "TELEGRAM_BOT_TOKEN=123456:test-token\n"
        "TELEGRAM_MAIN_CHAT_ID=123456\n"
        "TELEGRAM_GERMAN_CHAT_ID=654321\n"
    )
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_MAIN_CHAT_ID", raising=False)
    monkeypatch.delenv("TELEGRAM_GERMAN_CHAT_ID", raising=False)

    fake_message = MagicMock()
    fake_message.content = [MagicMock(type="text", text="mocked reply")]
    fake_anthropic_client = MagicMock()
    fake_anthropic_client.messages.create.return_value = fake_message
    fake_gmail_service = MagicMock()

    with patch("kancha.main.Anthropic", return_value=fake_anthropic_client), patch(
        "kancha.main.build_gmail_service", return_value=fake_gmail_service
    ):
        telegram_interface, _scheduler = build_app(env_path=str(env_file))

    result = telegram_interface._core_agent.handle_message("anything", chat_id=123456)

    assert (
        result
        == "No email draft is currently in progress. New emails get drafted "
        "automatically every 5 minutes."
    )


def test_build_app_routes_german_channel_to_german(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "ANTHROPIC_API_KEY=test-key\n"
        "TELEGRAM_BOT_TOKEN=123456:test-token\n"
        "TELEGRAM_MAIN_CHAT_ID=123456\n"
        "TELEGRAM_GERMAN_CHAT_ID=654321\n"
    )
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_MAIN_CHAT_ID", raising=False)
    monkeypatch.delenv("TELEGRAM_GERMAN_CHAT_ID", raising=False)

    fake_message = MagicMock()
    fake_message.content = [MagicMock(type="text", text="Guten Tag!")]
    fake_anthropic_client = MagicMock()
    fake_anthropic_client.messages.create.return_value = fake_message
    fake_gmail_service = MagicMock()

    with patch("kancha.main.Anthropic", return_value=fake_anthropic_client), patch(
        "kancha.main.build_gmail_service", return_value=fake_gmail_service
    ):
        telegram_interface, _scheduler = build_app(env_path=str(env_file))

    result = telegram_interface._core_agent.handle_message("Hallo!", chat_id=654321)

    assert result == "Guten Tag!"
