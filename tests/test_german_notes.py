from kancha.german.notes import add_note, init_schema, recent_notes
from kancha.storage.db import get_connection


def test_recent_notes_empty_before_any_added(tmp_path):
    conn = get_connection(str(tmp_path / "test.db"))
    init_schema(conn)

    assert recent_notes(conn) == []


def test_add_note_then_recent_notes_returns_it(tmp_path):
    conn = get_connection(str(tmp_path / "test.db"))
    init_schema(conn)

    add_note(conn, 'confuses dative/accusative after "mit"')

    assert recent_notes(conn) == ['confuses dative/accusative after "mit"']


def test_recent_notes_returns_most_recent_first_and_respects_limit(tmp_path):
    conn = get_connection(str(tmp_path / "test.db"))
    init_schema(conn)

    add_note(conn, "note 1")
    add_note(conn, "note 2")
    add_note(conn, "note 3")

    assert recent_notes(conn, limit=2) == ["note 3", "note 2"]
