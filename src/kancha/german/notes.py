import sqlite3


def init_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS german_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            note TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()


def add_note(conn: sqlite3.Connection, note: str) -> None:
    conn.execute(
        "INSERT INTO german_notes (note, created_at) VALUES (?, datetime('now'))",
        (note,),
    )
    conn.commit()


def recent_notes(conn: sqlite3.Connection, limit: int = 10) -> list[str]:
    rows = conn.execute(
        "SELECT note FROM german_notes ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    return [row["note"] for row in rows]
