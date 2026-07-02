import base64

from kancha.gmail.client import extract_body_text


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
