import base64
from unittest.mock import MagicMock

from kancha.gmail.client import extract_body_text, get_message, list_unread_message_ids


def _b64(text: str) -> str:
    return base64.urlsafe_b64encode(text.encode()).decode()


def test_extract_body_text_prefers_plain_over_html():
    payload = {
        "mimeType": "multipart/alternative",
        "parts": [
            {"mimeType": "text/html", "body": {"data": _b64("<p>Hi</p>")}},
            {"mimeType": "text/plain", "body": {"data": _b64("Hi plain")}},
        ],
    }

    assert extract_body_text(payload) == "Hi plain"


def test_extract_body_text_finds_plain_text_nested_in_parts():
    payload = {
        "mimeType": "multipart/mixed",
        "parts": [
            {
                "mimeType": "multipart/alternative",
                "parts": [
                    {"mimeType": "text/html", "body": {"data": _b64("<p>Hi</p>")}},
                    {"mimeType": "text/plain", "body": {"data": _b64("Hi nested plain")}},
                ],
            }
        ],
    }

    assert extract_body_text(payload) == "Hi nested plain"


def test_extract_body_text_falls_back_to_stripped_html():
    payload = {
        "mimeType": "text/html",
        "body": {"data": _b64("<p>Only <b>html</b> here</p>")},
    }

    assert extract_body_text(payload) == "Only html here"


def test_extract_body_text_returns_empty_string_when_no_body():
    payload = {"mimeType": "multipart/mixed", "parts": []}

    assert extract_body_text(payload) == ""


def test_list_unread_message_ids_returns_ids():
    service = MagicMock()
    service.users.return_value.messages.return_value.list.return_value.execute.return_value = {
        "messages": [{"id": "abc123"}, {"id": "def456"}]
    }

    ids = list_unread_message_ids(service)

    assert ids == ["abc123", "def456"]
    service.users.return_value.messages.return_value.list.assert_called_once_with(
        userId="me", q="is:unread", labelIds=["INBOX"]
    )


def test_list_unread_message_ids_returns_empty_list_when_no_messages():
    service = MagicMock()
    service.users.return_value.messages.return_value.list.return_value.execute.return_value = {}

    ids = list_unread_message_ids(service)

    assert ids == []


def test_get_message_extracts_headers_and_body():
    service = MagicMock()
    service.users.return_value.messages.return_value.get.return_value.execute.return_value = {
        "payload": {
            "headers": [
                {"name": "Subject", "value": "Meeting tomorrow"},
                {"name": "From", "value": "alice@example.com"},
            ],
            "mimeType": "text/plain",
            "body": {"data": _b64("Hello, see you tomorrow.")},
        }
    }

    message = get_message(service, "abc123")

    assert message == {
        "id": "abc123",
        "subject": "Meeting tomorrow",
        "from": "alice@example.com",
        "body": "Hello, see you tomorrow.",
    }
    service.users.return_value.messages.return_value.get.assert_called_once_with(
        userId="me", id="abc123", format="full"
    )
