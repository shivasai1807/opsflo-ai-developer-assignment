import sqlite3

from config import DB_PATH
from models import ComplaintResult


def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def create_table():
    conn = _connect()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS maintenance_complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                complaint TEXT NOT NULL,
                category TEXT NOT NULL
                    CHECK (category IN ('Electrical', 'Mechanical', 'Sensor', 'Unknown')),
                priority TEXT NOT NULL
                    CHECK (priority IN ('Low', 'Medium', 'High')),
                reason TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def save_complaint(complaint_text: str, result: ComplaintResult) -> int:
    create_table()
    conn = _connect()
    try:
        cursor = conn.execute(
            "INSERT INTO maintenance_complaints (complaint, category, priority, reason) "
            "VALUES (?, ?, ?, ?)",
            (complaint_text, result.category, result.priority, result.reason),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def list_complaints() -> list:
    create_table()
    conn = _connect()
    try:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT id, complaint, category, priority, reason, created_at "
            "FROM maintenance_complaints ORDER BY id"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()
