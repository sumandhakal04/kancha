from kancha.gmail.delivery_attempts import clear_attempts, init_schema, record_attempt
from kancha.storage.db import get_connection


def test_record_attempt_starts_at_one(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)

    assert record_attempt(db_conn, "msg-1") == 1


def test_record_attempt_increments_on_repeated_calls(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)

    record_attempt(db_conn, "msg-1")
    record_attempt(db_conn, "msg-1")
    result = record_attempt(db_conn, "msg-1")

    assert result == 3


def test_record_attempt_tracks_message_ids_independently(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)

    record_attempt(db_conn, "msg-1")
    result = record_attempt(db_conn, "msg-2")

    assert result == 1


def test_clear_attempts_resets_count(tmp_path):
    db_conn = get_connection(str(tmp_path / "test.db"))
    init_schema(db_conn)
    record_attempt(db_conn, "msg-1")
    record_attempt(db_conn, "msg-1")

    clear_attempts(db_conn, "msg-1")

    assert record_attempt(db_conn, "msg-1") == 1
