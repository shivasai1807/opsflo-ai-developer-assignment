import sqlite3

import pytest

import database
from models import ComplaintResult


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "db" / "test.db")


def test_save_and_list():
    database.create_table()
    result = ComplaintResult(category="Mechanical", priority="Medium", reason="Belt slipping.")
    record_id = database.save_complaint("Belt is slipping", result)

    records = database.list_complaints()
    assert len(records) == 1
    assert records[0]["id"] == record_id
    assert records[0]["complaint"] == "Belt is slipping"
    assert records[0]["category"] == "Mechanical"
    assert records[0]["priority"] == "Medium"
    assert records[0]["created_at"]


def test_list_empty():
    database.create_table()
    assert database.list_complaints() == []


def test_sql_injection_text_is_stored_as_data():
    result = ComplaintResult(category="Unknown", priority="Low", reason="Unclear.")
    text = "x'); DROP TABLE maintenance_complaints; --"
    database.save_complaint(text, result)
    assert database.list_complaints()[0]["complaint"] == text


def test_database_rejects_invalid_values():
    database.create_table()
    conn = sqlite3.connect(database.DB_PATH)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO maintenance_complaints (complaint, category, priority, reason) "
            "VALUES (?, ?, ?, ?)",
            ("x", "Plumbing", "High", "r"),
        )
    conn.close()
