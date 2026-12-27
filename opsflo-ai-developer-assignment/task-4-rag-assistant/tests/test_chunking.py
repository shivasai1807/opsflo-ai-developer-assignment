from chunking import chunk_documents
from config import CHUNK_SIZE
from document_loader import load_documents


def test_chunks_stay_within_limit_and_keep_their_source():
    documents = load_documents()
    sources = {document.metadata["source"] for document in documents}

    chunks = chunk_documents(documents)

    assert all(len(chunk.page_content) <= CHUNK_SIZE for chunk in chunks)
    assert all(chunk.metadata.get("source") in sources for chunk in chunks)
    assert {chunk.metadata["source"] for chunk in chunks} == sources
