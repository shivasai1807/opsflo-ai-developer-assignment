import pytest

import vector_store
from ingest import ingest
from retriever import retrieve_chunks


@pytest.fixture(scope="module", autouse=True)
def temporary_database(tmp_path_factory):
    """Ingest into a temporary folder, so tests never touch vector_db/."""
    with pytest.MonkeyPatch.context() as patch:
        folder = tmp_path_factory.mktemp("vector_db")
        patch.setattr(vector_store, "VECTOR_DB_DIR", str(folder))
        ingest()
        yield


def test_conveyor_question_returns_conveyor_document_first():
    chunks = retrieve_chunks("Why is my conveyor belt shaking?")

    assert chunks[0]["source"] == "conveyor_belt.txt"


def test_unrelated_question_is_refused():
    assert retrieve_chunks("Who invented the telephone?") == []
