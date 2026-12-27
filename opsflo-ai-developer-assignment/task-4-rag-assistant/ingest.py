"""Loads the documents, splits them into chunks and stores them in ChromaDB."""

from chunking import chunk_documents
from document_loader import load_documents
from vector_store import reset_collection


def ingest():
    """Rebuild the vector database and return the number of stored chunks."""
    documents = load_documents()
    chunks = chunk_documents(documents)

    store = reset_collection()
    store.add_documents(chunks)

    count = len(store.get()["ids"])
    print(f"Stored {count} chunks from {len(documents)} documents.")
    return count


if __name__ == "__main__":
    ingest()
