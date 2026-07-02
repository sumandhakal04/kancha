from kancha.gmail.processed import init_schema, is_processed, mark_processed
from kancha.storage.db import get_connection


def test_is_processed_false_before_marking(tmp_path):
    conn = get_connection(str(tmp_path / "test.db"))
    init_schema(conn)

    assert is_processed(conn, "msg-1") is False


def test_mark_processed_then_is_processed_true(tmp_path):
    conn = get_connection(str(tmp_path / "test.db"))
    init_schema(conn)

    mark_processed(conn, "msg-1")

    assert is_processed(conn, "msg-1") is True


def test_mark_processed_is_idempotent(tmp_path):
    conn = get_connection(str(tmp_path / "test.db"))
    init_schema(conn)

    mark_processed(conn, "msg-1")
    mark_processed(conn, "msg-1")

    assert is_processed(conn, "msg-1") is True
