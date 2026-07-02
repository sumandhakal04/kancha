from kancha.storage.db import get_connection


def test_get_connection_creates_file_and_supports_round_trip(tmp_path):
    db_path = tmp_path / "sub" / "kancha.db"
    conn = get_connection(str(db_path))

    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, value TEXT)")
    conn.execute("INSERT INTO t (value) VALUES (?)", ("hello",))
    conn.commit()

    row = conn.execute("SELECT value FROM t WHERE id = 1").fetchone()

    assert db_path.exists()
    assert row["value"] == "hello"

    conn.close()
