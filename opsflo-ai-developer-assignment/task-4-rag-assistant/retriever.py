"""Finds the chunks closest to a question."""

from config import TOP_K
from vector_store import get_vector_store


def retrieve_chunks(question, k=TOP_K):
    """Return the closest chunks, best first. A lower distance is closer."""
    results = get_vector_store().similarity_search_with_score(question, k=k)
    return [
        {
            "text": document.page_content,
            "source": document.metadata["source"],
            "distance": float(distance),
        }
        for document, distance in results
    ]
