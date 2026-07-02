import sqlite3


def init_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS processed_emails (
            gmail_message_id TEXT PRIMARY KEY,
            processed_at TEXT NOT NULL
        )
        """
    )
    conn.commit()


def is_processed(conn: sqlite3.Connection, gmail_message_id: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM processed_emails WHERE gmail_message_id = ?",
        (gmail_message_id,),
    ).fetchone()
    return row is not None


def mark_processed(conn: sqlite3.Connection, gmail_message_id: str) -> None:
    conn.execute(
        "INSERT OR IGNORE INTO processed_emails (gmail_message_id, processed_at) "
        "VALUES (?, datetime('now'))",
        (gmail_message_id,),
    )
    conn.commit()
