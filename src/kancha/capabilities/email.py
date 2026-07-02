from kancha.gmail.client import get_message, list_unread_message_ids
from kancha.gmail.delivery_attempts import clear_attempts, record_attempt
from kancha.gmail.processed import is_processed
from kancha.gmail.processed import mark_processed as _mark_processed


_TELEGRAM_MAX_MESSAGE_LENGTH = 4096
_TRUNCATION_MARKER = "...[truncated]"
_MAX_DELIVERY_ATTEMPTS = 3


def _extract_text(response) -> str:
    return next(block.text for block in response.content if block.type == "text")


class EmailCapability:
    name = "email"

    def __init__(self, client, gmail_service, db_conn):
        self._client = client
        self._gmail_service = gmail_service
        self._db_conn = db_conn
        self._pending: dict | None = None

    def check_for_new_emails(self) -> list[tuple[str, str]]:
        """Returns (message_id, text) pairs for new, unprocessed emails.

        Does not mark emails processed — the caller must call
        mark_processed(message_id) once it has confirmed delivery, so a
        failed send doesn't silently drop the email forever.
        """
        results = []
        for message_id in list_unread_message_ids(self._gmail_service):
            if is_processed(self._db_conn, message_id):
                continue
            message = get_message(self._gmail_service, message_id)
            draft = self._draft_reply(message["body"])
            text = self._format_new_email_message(message, draft)
            self._pending = {"original_body": message["body"], "draft": draft}
            results.append((message_id, text))
        return results

    def mark_processed(self, message_id: str) -> None:
        clear_attempts(self._db_conn, message_id)
        _mark_processed(self._db_conn, message_id)

    def record_delivery_failure(self, message_id: str) -> bool:
        """Records a failed delivery attempt for message_id.

        Returns True once _MAX_DELIVERY_ATTEMPTS has been reached, telling
        the caller to give up retrying (a persistently-failing send should
        not be redrafted and retried forever).
        """
        attempts = record_attempt(self._db_conn, message_id)
        return attempts >= _MAX_DELIVERY_ATTEMPTS

    def _format_new_email_message(self, message: dict, draft: str) -> str:
        header = f"New email from {message['from']} — {message['subject']}\n\nOriginal:\n"
        footer = f"\n\nDraft reply:\n{draft}"
        original_body = message["body"]

        budget = _TELEGRAM_MAX_MESSAGE_LENGTH - len(header) - len(footer) - len(_TRUNCATION_MARKER)
        if len(original_body) > budget:
            original_body = original_body[:max(budget, 0)] + _TRUNCATION_MARKER

        return f"{header}{original_body}{footer}"

    def handle(self, message: str) -> str:
        if self._pending is None:
            return (
                "No email draft is currently in progress. New emails get "
                "drafted automatically every 5 minutes."
            )

        response = self._client.messages.create(
            model="claude-sonnet-5",
            max_tokens=1024,
            thinking={"type": "disabled"},
            messages=[
                {
                    "role": "user",
                    "content": (
                        "Original email:\n"
                        f"{self._pending['original_body']}\n\n"
                        "Current draft reply:\n"
                        f"{self._pending['draft']}\n\n"
                        "User instruction:\n"
                        f"{message}\n\n"
                        "Respond to the user's instruction. This may mean "
                        "revising the draft reply, translating the original "
                        "email, or something else they're asking for."
                    ),
                }
            ],
        )
        result = _extract_text(response)
        self._pending["draft"] = result
        return result

    def _draft_reply(self, original_body: str) -> str:
        response = self._client.messages.create(
            model="claude-sonnet-5",
            max_tokens=1024,
            thinking={"type": "disabled"},
            messages=[
                {
                    "role": "user",
                    "content": (
                        "Draft a reply to this email. Match the reply's "
                        "language to the original email's language.\n\n"
                        f"Original email:\n{original_body}"
                    ),
                }
            ],
        )
        return _extract_text(response)
