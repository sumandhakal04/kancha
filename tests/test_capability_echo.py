from unittest.mock import MagicMock

from kancha.capabilities.echo import EchoCapability


def test_handle_returns_claude_response_text():
    fake_client = MagicMock()
    fake_message = MagicMock()
    fake_message.content = [MagicMock(type="text", text="hello back")]
    fake_client.messages.create.return_value = fake_message

    capability = EchoCapability(fake_client)
    result = capability.handle("hi")

    assert result == "hello back"
    fake_client.messages.create.assert_called_once_with(
        model="claude-sonnet-5",
        max_tokens=256,
        messages=[{"role": "user", "content": "hi"}],
    )
