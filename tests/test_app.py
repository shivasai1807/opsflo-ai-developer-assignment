"""Runs the web app with fake Gemini replies, so no API calls are made."""

from pathlib import Path
from types import SimpleNamespace

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

import task_loader
from task_loader import TASK_1_DIR, TASK_4_DIR, load_task

APP = str(Path(__file__).resolve().parent.parent / "app.py")


class FakeAgent:
    """Stands in for the Task 1 modules."""

    def __init__(self, error=None):
        self.error = error
        self.saved = []
        reply = {"category": "Electrical", "priority": "High", "reason": "Sparking."}
        self.reply = SimpleNamespace(model_dump=lambda: reply)

    def classify_complaint(self, complaint):
        if self.error:
            raise self.error
        return self.reply

    def save_complaint(self, complaint, result):
        self.saved.append(complaint)
        return len(self.saved)


class FakeAssistant:
    """Stands in for the Task 4 modules."""

    def ingest(self):
        pass

    def answer_question(self, question):
        chunk = {"text": "Grease every 2000 hours.", "source": "motor.txt", "distance": 0.2}
        return {"answer": "Every 2000 hours.", "chunks": [chunk], "refused": False}


@pytest.fixture
def start(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    def _start(agent=None):
        agent = agent or FakeAgent()
        assistant = FakeAssistant()

        def fake_load(folder, names):
            return dict.fromkeys(names, agent if folder == TASK_1_DIR else assistant)

        monkeypatch.setattr(task_loader, "load_task", fake_load)
        st.cache_resource.clear()
        return AppTest.from_file(APP, default_timeout=30).run()

    yield _start
    st.cache_resource.clear()


def test_tasks_keep_their_own_config():
    task_1 = load_task(TASK_1_DIR, ["config"])["config"]
    task_4 = load_task(TASK_4_DIR, ["config"])["config"]
    assert hasattr(task_1, "DB_PATH") and not hasattr(task_1, "TOP_K")
    assert hasattr(task_4, "TOP_K") and not hasattr(task_4, "DB_PATH")


def test_complaint_shows_json_and_is_saved(start):
    agent = FakeAgent()
    app = start(agent)
    app.text_area[0].input("Motor is sparking")
    app.button[0].click().run()

    assert not app.exception
    assert [metric.value for metric in app.metric] == ["Electrical", "High"]
    assert '"category"' in app.json[0].value
    assert agent.saved == ["Motor is sparking"]


def test_blank_complaint_is_rejected(start):
    agent = FakeAgent()
    app = start(agent)
    app.button[0].click().run()
    assert app.warning[0].value == "Type a complaint first."
    assert agent.saved == []


def test_failed_classification_saves_nothing_and_hides_details(start):
    class ClassificationError(Exception):
        pass

    agent = FakeAgent(ClassificationError("secret provider detail"))
    app = start(agent)
    app.text_area[0].input("Motor is sparking")
    app.button[0].click().run()

    assert "Nothing was saved" in app.error[0].value
    assert "secret" not in app.error[0].value
    assert agent.saved == []


def test_question_shows_answer_and_chunks(start):
    app = start()
    app.text_input[0].input("How often should bearings be greased?")
    app.button[1].click().run()

    assert not app.exception
    assert "Every 2000 hours." in [item.value for item in app.markdown]
    assert "motor.txt" in app.expander[0].label
    assert app.text[0].value == "Grease every 2000 hours."
