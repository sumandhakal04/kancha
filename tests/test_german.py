from unittest.mock import MagicMock

from kancha.capabilities.german import GermanCapability
from kancha.german.notes import add_note, init_schema, recent_notes
from kancha.storage.db import get_connection


def _fake_client(reply_text: str):
    fake_message = MagicMock()
    fake_message.content = [MagicMock(type="text", text=reply_text)]
    fake_client = MagicMock()
    fake_client.messages.create.return_value = fake_message
    return fake_client


def test_daily_push_uses_haiku_model(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)
    fake_client = _fake_client("Wort 1: laufen (to run)\nWort 2: die Ausdauer (endurance)")
    capability = GermanCapability(client=fake_client, db_conn=db_conn)

    result = capability.daily_push()

    assert result == "Wort 1: laufen (to run)\nWort 2: die Ausdauer (endurance)"
    call_kwargs = fake_client.messages.create.call_args.kwargs
    assert call_kwargs["model"] == "claude-haiku-4-5"


def test_daily_push_includes_recent_notes_in_prompt(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)
    add_note(db_conn, "confuses dative/accusative")
    fake_client = _fake_client("practice content")
    capability = GermanCapability(client=fake_client, db_conn=db_conn)

    capability.daily_push()

    prompt = fake_client.messages.create.call_args.kwargs["messages"][0]["content"]
    assert "confuses dative/accusative" in prompt


def test_handle_uses_sonnet_with_thinking_disabled_and_strips_note_line(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)
    fake_client = _fake_client(
        'Das klingt gut!\nNOTE: confuses dative/accusative after "mit"'
    )
    capability = GermanCapability(client=fake_client, db_conn=db_conn)

    result = capability.handle("Ich gehe mit den Bus.")

    assert result == "Das klingt gut!"
    assert recent_notes(db_conn) == ['confuses dative/accusative after "mit"']

    call_kwargs = fake_client.messages.create.call_args.kwargs
    assert call_kwargs["model"] == "claude-sonnet-5"
    assert call_kwargs["thinking"] == {"type": "disabled"}
    assert fake_client.messages.create.call_count == 1


def test_handle_does_not_store_note_when_none_present(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)
    fake_client = _fake_client("Sehr gut, alles korrekt!")
    capability = GermanCapability(client=fake_client, db_conn=db_conn)

    result = capability.handle("Ich habe heute gut geschlafen.")

    assert result == "Sehr gut, alles korrekt!"
    assert recent_notes(db_conn) == []


def test_handle_includes_recent_notes_for_analysis_requests(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)
    add_note(db_conn, "confuses dative/accusative")
    add_note(db_conn, "wrong word order in subordinate clauses")
    fake_client = _fake_client(
        "You keep mixing up dative and accusative, and subordinate clause word order."
    )
    capability = GermanCapability(client=fake_client, db_conn=db_conn)

    result = capability.handle("Can you analyse my shortcomings?")

    assert (
        result
        == "You keep mixing up dative and accusative, and subordinate clause word order."
    )
    call_kwargs = fake_client.messages.create.call_args.kwargs
    assert call_kwargs["model"] == "claude-sonnet-5"
    assert call_kwargs["thinking"] == {"type": "disabled"}
    assert fake_client.messages.create.call_count == 1
    prompt = call_kwargs["messages"][0]["content"]
    assert "confuses dative/accusative" in prompt
    assert "wrong word order in subordinate clauses" in prompt


def test_handle_notes_context_when_none_recorded(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)
    fake_client = _fake_client("Hallo! Wie kann ich dir helfen?")
    capability = GermanCapability(client=fake_client, db_conn=db_conn)

    capability.handle("Hallo!")

    prompt = fake_client.messages.create.call_args.kwargs["messages"][0]["content"]
    assert "No recurring mistakes have been recorded yet" in prompt
