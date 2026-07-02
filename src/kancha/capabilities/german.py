from kancha.german.notes import add_note, recent_notes


def _extract_text(response) -> str:
    return next(block.text for block in response.content if block.type == "text")


class GermanCapability:
    name = "german"

    def __init__(self, client, db_conn):
        self._client = client
        self._db_conn = db_conn

    def daily_push(self) -> str:
        notes = recent_notes(self._db_conn, limit=5)
        notes_context = (
            f"The learner has recently struggled with: {'; '.join(notes)}. "
            "Where relevant, work these into today's vocabulary or exercise.\n\n"
            if notes
            else ""
        )
        response = self._client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=512,
            messages=[
                {
                    "role": "user",
                    "content": (
                        "You are a German B2 tutor. Generate a short daily "
                        "practice message: 3-4 vocabulary words with "
                        "translations, and one short exercise or tip. "
                        "Calibrate everything to B2 level.\n\n"
                        f"{notes_context}"
                    ),
                }
            ],
        )
        return _extract_text(response)

    def handle(self, message: str) -> str:
        if self._classify_intent(message) == "analysis":
            return self._analyse_mistakes()
        return self._chat(message)

    def _classify_intent(self, message: str) -> str:
        response = self._client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=10,
            thinking={"type": "disabled"},
            messages=[
                {
                    "role": "user",
                    "content": (
                        "Classify this message from a German language "
                        "learner talking to their tutor bot. Respond with "
                        "exactly one word: 'analysis' if they're asking for "
                        "a summary or analysis of their mistakes, "
                        "weaknesses, or progress (e.g. 'analyse my "
                        "mistakes', 'what are my shortcomings', 'how am I "
                        "doing'), or 'chat' for a normal conversational "
                        "message.\n\n"
                        f"Message: {message}"
                    ),
                }
            ],
        )
        classification = _extract_text(response).strip().lower()
        return "analysis" if "analysis" in classification else "chat"

    def _analyse_mistakes(self) -> str:
        notes = recent_notes(self._db_conn, limit=20)
        if not notes:
            return (
                "No recurring mistakes tracked yet — keep practicing and "
                "I'll start noticing patterns!"
            )
        response = self._client.messages.create(
            model="claude-sonnet-5",
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": (
                        "You are a German B2 tutor. Below are recurring "
                        "mistakes and gaps recorded from a learner's "
                        "practice sessions. Write a helpful, encouraging "
                        "summary in English of the patterns you notice and "
                        "what they should focus on, quoting German examples "
                        "where useful.\n\n"
                        f"Recorded notes: {'; '.join(notes)}"
                    ),
                }
            ],
        )
        return _extract_text(response)

    def _chat(self, message: str) -> str:
        notes = recent_notes(self._db_conn, limit=5)
        notes_context = (
            f"The learner has recently struggled with: {'; '.join(notes)}.\n\n"
            if notes
            else ""
        )
        response = self._client.messages.create(
            model="claude-sonnet-5",
            max_tokens=1024,
            thinking={"type": "disabled"},
            messages=[
                {
                    "role": "user",
                    "content": (
                        "You are a German conversation partner and B2-level "
                        "tutor. Respond in German, continuing the "
                        "conversation naturally. If the learner made a "
                        "grammar or vocabulary mistake, gently correct it, "
                        "and if a native speaker would phrase something "
                        "differently, suggest that too — not just the "
                        "textbook-correct alternative.\n\n"
                        f"{notes_context}"
                        "At the very end of your response, on its own line, "
                        "if this exchange reveals a mistake worth "
                        "remembering for future review, add a line starting "
                        "with 'NOTE: ' followed by a short one-line "
                        "description of the mistake pattern. If nothing "
                        "notable, omit this line entirely.\n\n"
                        f"Learner's message: {message}"
                    ),
                }
            ],
        )
        text = _extract_text(response)
        note_line = None
        reply_lines = []
        for line in text.splitlines():
            if line.startswith("NOTE: "):
                note_line = line[len("NOTE: "):].strip()
            else:
                reply_lines.append(line)
        if note_line:
            add_note(self._db_conn, note_line)
        return "\n".join(reply_lines).strip()
