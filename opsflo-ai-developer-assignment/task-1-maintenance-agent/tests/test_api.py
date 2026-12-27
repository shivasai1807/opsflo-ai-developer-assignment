import pytest
from fastapi.testclient import TestClient

import api
import database
from classifier import ClassificationError
from models import ComplaintResult

client = TestClient(api.app)


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "db" / "test.db")


def test_post_saves_record(monkeypatch):
    fake = ComplaintResult(category="Electrical", priority="High", reason="Sparking.")
    monkeypatch.setattr(api, "classify_complaint", lambda _: fake)

    response = client.post("/complaints", json={"complaint": "  Motor is sparking  "})

    assert response.status_code == 201
    assert response.json()["category"] == "Electrical"
    records = database.list_complaints()
    assert records[0]["id"] == response.json()["id"]
    assert records[0]["complaint"] == "Motor is sparking"


def test_blank_complaint_rejected(monkeypatch):
    called = []
    monkeypatch.setattr(api, "classify_complaint", lambda c: called.append(c))

    response = client.post("/complaints", json={"complaint": "   "})

    assert response.status_code == 422
    assert called == []
    assert database.list_complaints() == []


def test_failed_classification_saves_nothing(monkeypatch):
    def failing(_):
        raise ClassificationError("secret provider detail")

    monkeypatch.setattr(api, "classify_complaint", failing)

    response = client.post("/complaints", json={"complaint": "Motor is broken"})

    assert response.status_code == 502
    assert "secret" not in response.text
    assert database.list_complaints() == []
