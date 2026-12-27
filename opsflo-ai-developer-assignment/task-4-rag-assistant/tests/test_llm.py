"""Gemini is replaced by a fake, so these tests make no API calls."""

from types import SimpleNamespace

import pytest

import llm_handler
import main
from config import REFUSAL_SENTENCE


class FakeGemini:
    calls = []

    def __init__(self, **settings):
        pass

    def invoke(self, messages):
        FakeGemini.calls.append(messages)
        return SimpleNamespace(text="Check the splice. (source: conveyor_belt.txt)")


@pytest.fixture(autouse=True)
def fake_gemini(monkeypatch):
    FakeGemini.calls = []
    monkeypatch.setattr(llm_handler, "ChatGoogleGenerativeAI", FakeGemini)


def test_refused_question_never_calls_gemini(monkeypatch):
    logged = []
    monkeypatch.setattr(main, "retrieve_chunks", lambda question: [])
    monkeypatch.setattr(main, "log_query", lambda *entry: logged.append(entry))

    result = main.answer_question("Who invented the telephone?")

    assert result["refused"] is True
    assert result["answer"] == REFUSAL_SENTENCE
    assert FakeGemini.calls == []
    assert len(logged) == 1


def test_prompt_labels_each_chunk_with_its_source():
    chunks = [{"source": "conveyor_belt.txt", "text": "Check the splice."}]

    llm_handler.generate_answer("Why is the belt shaking?", chunks)

    human_message = FakeGemini.calls[0][1][1]
    assert "[Source: conveyor_belt.txt]\nCheck the splice." in human_message
