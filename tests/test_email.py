import base64
from unittest.mock import MagicMock

from kancha.capabilities.email import EmailCapability
from kancha.gmail.delivery_attempts import init_schema as init_delivery_attempts_schema
from kancha.gmail.delivery_attempts import record_attempt
from kancha.gmail.processed import init_schema, is_processed
from kancha.storage.db import get_connection


def _b64(text: str) -> str:
    return base64.urlsafe_b64encode(text.encode()).decode()


def _fake_gmail_service(message_id: str, from_addr: str, subject: str, body: str):
    service = MagicMock()
    service.users.return_value.messages.return_value.list.return_value.execute.return_value = {
        "messages": [{"id": message_id}]
    }
    service.users.return_value.messages.return_value.get.return_value.execute.return_value = {
        "payload": {
            "headers": [
                {"name": "Subject", "value": subject},
                {"name": "From", "value": from_addr},
            ],
            "mimeType": "text/plain",
            "body": {"data": _b64(body)},
        }
    }
    return service


def _fake_claude_client(reply_text: str):
    fake_message = MagicMock()
    fake_message.content = [MagicMock(type="text", text=reply_text)]
    fake_client = MagicMock()
    fake_client.messages.create.return_value = fake_message
    return fake_client


def test_check_for_new_emails_drafts_and_returns_message(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)
    gmail_service = _fake_gmail_service("msg-1", "alice@example.com", "Hi", "Original body")
    claude_client = _fake_claude_client("Drafted reply text")
    capability = EmailCapability(
        client=claude_client, gmail_service=gmail_service, db_conn=db_conn
    )

    messages = capability.check_for_new_emails()

    assert len(messages) == 1
    message_id, text = messages[0]
    assert message_id == "msg-1"
    assert "Original body" in text
    assert "Drafted reply text" in text


def test_check_for_new_emails_does_not_mark_processed(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)
    gmail_service = _fake_gmail_service("msg-1", "alice@example.com", "Hi", "Original body")
    claude_client = _fake_claude_client("Drafted reply text")
    capability = EmailCapability(
        client=claude_client, gmail_service=gmail_service, db_conn=db_conn
    )

    capability.check_for_new_emails()

    # Marking processed is the caller's job, done only after a confirmed
    # delivery — a failed send must not silently drop the email forever.
    assert is_processed(db_conn, "msg-1") is False


def test_mark_processed_prevents_reprocessing(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)
    init_delivery_attempts_schema(db_conn)
    gmail_service = _fake_gmail_service("msg-1", "alice@example.com", "Hi", "Original body")
    claude_client = _fake_claude_client("Drafted reply text")
    capability = EmailCapability(
        client=claude_client, gmail_service=gmail_service, db_conn=db_conn
    )

    first = capability.check_for_new_emails()
    capability.mark_processed("msg-1")
    second = capability.check_for_new_emails()

    assert len(first) == 1
    assert len(second) == 0


def test_check_for_new_emails_truncates_long_original_body(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)
    long_body = "x" * 10000
    gmail_service = _fake_gmail_service("msg-1", "alice@example.com", "Hi", long_body)
    claude_client = _fake_claude_client("Drafted reply text")
    capability = EmailCapability(
        client=claude_client, gmail_service=gmail_service, db_conn=db_conn
    )

    messages = capability.check_for_new_emails()

    assert len(messages) == 1
    _message_id, text = messages[0]
    assert len(text) <= 4096
    assert "...[truncated]" in text
    assert "Drafted reply text" in text
    # The full, untruncated body is still kept for handle()'s prompt context.
    assert capability._pending["original_body"] == long_body


def test_check_for_new_emails_skips_already_processed(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)
    init_delivery_attempts_schema(db_conn)
    gmail_service = _fake_gmail_service("msg-1", "alice@example.com", "Hi", "Original body")
    claude_client = _fake_claude_client("Drafted reply text")
    capability = EmailCapability(
        client=claude_client, gmail_service=gmail_service, db_conn=db_conn
    )

    first = capability.check_for_new_emails()
    capability.mark_processed("msg-1")
    second = capability.check_for_new_emails()

    assert len(first) == 1
    assert len(second) == 0


def test_handle_returns_no_draft_message_when_nothing_pending(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)
    capability = EmailCapability(
        client=MagicMock(), gmail_service=MagicMock(), db_conn=db_conn
    )

    result = capability.handle("anything")

    assert "No email draft" in result


def test_handle_revises_pending_draft(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)
    gmail_service = _fake_gmail_service("msg-1", "alice@example.com", "Hi", "Original body")
    claude_client = _fake_claude_client("Drafted reply text")
    capability = EmailCapability(
        client=claude_client, gmail_service=gmail_service, db_conn=db_conn
    )
    capability.check_for_new_emails()

    claude_client.messages.create.return_value.content = [
        MagicMock(type="text", text="Shorter revised reply")
    ]
    result = capability.handle("make it shorter")

    assert result == "Shorter revised reply"
    call_kwargs = claude_client.messages.create.call_args.kwargs
    assert call_kwargs["model"] == "claude-sonnet-5"
    assert call_kwargs["thinking"] == {"type": "disabled"}
    prompt = call_kwargs["messages"][0]["content"]
    assert "Original body" in prompt
    assert "Drafted reply text" in prompt
    assert "make it shorter" in prompt


def test_record_delivery_failure_does_not_give_up_before_threshold(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_delivery_attempts_schema(db_conn)
    capability = EmailCapability(
        client=MagicMock(), gmail_service=MagicMock(), db_conn=db_conn
    )

    assert capability.record_delivery_failure("msg-1") is False
    assert capability.record_delivery_failure("msg-1") is False


def test_record_delivery_failure_gives_up_at_threshold(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_delivery_attempts_schema(db_conn)
    capability = EmailCapability(
        client=MagicMock(), gmail_service=MagicMock(), db_conn=db_conn
    )

    capability.record_delivery_failure("msg-1")
    capability.record_delivery_failure("msg-1")

    assert capability.record_delivery_failure("msg-1") is True


def test_mark_processed_clears_delivery_attempts(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)
    init_delivery_attempts_schema(db_conn)
    record_attempt(db_conn, "msg-1")
    record_attempt(db_conn, "msg-1")
    capability = EmailCapability(
        client=MagicMock(), gmail_service=MagicMock(), db_conn=db_conn
    )

    capability.mark_processed("msg-1")

    # Attempt count reset — a later reuse of this message_id (unlikely but
    # cheap to guard) starts a fresh count rather than inheriting stale ones.
    assert record_attempt(db_conn, "msg-1") == 1


def test_draft_reply_uses_sonnet_with_thinking_disabled(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)
    gmail_service = _fake_gmail_service("msg-1", "alice@example.com", "Hi", "Original body")
    claude_client = _fake_claude_client("Drafted reply text")
    capability = EmailCapability(
        client=claude_client, gmail_service=gmail_service, db_conn=db_conn
    )

    capability.check_for_new_emails()

    call_kwargs = claude_client.messages.create.call_args.kwargs
    assert call_kwargs["model"] == "claude-sonnet-5"
    assert call_kwargs["thinking"] == {"type": "disabled"}
