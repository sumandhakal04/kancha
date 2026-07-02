import base64
import re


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
