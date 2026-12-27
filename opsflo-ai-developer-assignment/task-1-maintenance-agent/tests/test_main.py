import pytest

import database
import main
from classifier import ClassificationError
from models import ComplaintResult


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "db" / "test.db")


def test_empty_input_rejected(monkeypatch, capsys):
    called = []
    monkeypatch.setattr("builtins.input", lambda _: "   ")
    monkeypatch.setattr(main, "classify_complaint", lambda c: called.append(c))

    with pytest.raises(SystemExit):
        main.main()

    assert "empty" in capsys.readouterr().out.lower()
    assert called == []
    assert database.list_complaints() == []


def test_failed_classification_saves_nothing(monkeypatch, capsys):
    def failing(_):
        raise ClassificationError("API down")

    monkeypatch.setattr("builtins.input", lambda _: "Motor is broken")
    monkeypatch.setattr(main, "classify_complaint", failing)

    with pytest.raises(SystemExit):
        main.main()

    assert "API down" in capsys.readouterr().out
    assert database.list_complaints() == []


def test_successful_flow_saves_record(monkeypatch, capsys):
    fake = ComplaintResult(category="Electrical", priority="High", reason="Sparking.")
    monkeypatch.setattr("builtins.input", lambda _: "  Motor is sparking  ")
    monkeypatch.setattr(main, "classify_complaint", lambda c: fake)

    main.main()

    out = capsys.readouterr().out
    assert '"category": "Electrical"' in out
    assert "Saved with ID: 1" in out
    records = database.list_complaints()
    assert len(records) == 1
    assert records[0]["complaint"] == "Motor is sparking"
