import sqlite3


def init_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS email_delivery_attempts (
            gmail_message_id TEXT PRIMARY KEY,
            attempts INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    conn.commit()


def record_attempt(conn: sqlite3.Connection, gmail_message_id: str) -> int:
    conn.execute(
        "INSERT INTO email_delivery_attempts (gmail_message_id, attempts) "
        "VALUES (?, 1) "
        "ON CONFLICT(gmail_message_id) DO UPDATE SET attempts = attempts + 1",
        (gmail_message_id,),
    )
    conn.commit()
    row = conn.execute(
        "SELECT attempts FROM email_delivery_attempts WHERE gmail_message_id = ?",
        (gmail_message_id,),
    ).fetchone()
    return row["attempts"]


def clear_attempts(conn: sqlite3.Connection, gmail_message_id: str) -> None:
    conn.execute(
        "DELETE FROM email_delivery_attempts WHERE gmail_message_id = ?",
        (gmail_message_id,),
    )
    conn.commit()
