"""Saves and opens the ChromaDB vector database."""

from pathlib import Path

from langchain_chroma import Chroma

from config import VECTOR_DB_DIR
from embeddings import LocalEmbeddings

BASE_DIR = Path(__file__).resolve().parent
COLLECTION_NAME = "maintenance_documents"


def get_vector_store():
    """Open the collection, creating it if it doesn't exist."""
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=LocalEmbeddings(),
        persist_directory=str(BASE_DIR / VECTOR_DB_DIR),
        collection_metadata={"hnsw:space": "cosine"},
    )


def reset_collection():
    """Empty the collection and return it, so re-ingesting adds no duplicates."""
    store = get_vector_store()
    store.reset_collection()
    return store
