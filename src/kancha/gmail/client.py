import base64
import os
import re

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


def _decode_part(data: str) -> str:
    padded = data + "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")


def _strip_html(html: str) -> str:
    text = re.sub(r"<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", text).strip()


def _search(payload: dict, mime_type_wanted: str) -> str | None:
    mime_type = payload.get("mimeType", "")
    data = payload.get("body", {}).get("data")
    if mime_type == mime_type_wanted and data:
        return _decode_part(data)
    for part in payload.get("parts") or []:
        result = _search(part, mime_type_wanted)
        if result is not None:
            return result
    return None


def extract_body_text(payload: dict) -> str:
    plain = _search(payload, "text/plain")
    if plain is not None:
        return plain
    html = _search(payload, "text/html")
    if html is not None:
        return _strip_html(html)
    return ""


SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


def build_gmail_service(credentials_path: str, token_path: str):
    creds = None
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_path, "w") as token_file:
            token_file.write(creds.to_json())
    return build("gmail", "v1", credentials=creds)


def list_unread_message_ids(service) -> list[str]:
    response = (
        service.users()
        .messages()
        .list(userId="me", q="is:unread", labelIds=["INBOX"])
        .execute()
    )
    return [msg["id"] for msg in response.get("messages", [])]


def get_message(service, message_id: str) -> dict:
    raw = (
        service.users()
        .messages()
        .get(userId="me", id=message_id, format="full")
        .execute()
    )
    headers = {h["name"]: h["value"] for h in raw["payload"].get("headers", [])}
    return {
        "id": message_id,
        "subject": headers.get("Subject", ""),
        "from": headers.get("From", ""),
        "body": extract_body_text(raw["payload"]),
    }
