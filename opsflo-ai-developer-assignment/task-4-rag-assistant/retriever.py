"""Finds the chunks closest to a question."""

from config import MAX_DISTANCE, TOP_K
from vector_store import get_vector_store


def retrieve_chunks(question, k=TOP_K):
    """Return the closest chunks, best first. A lower distance is closer.

    Return an empty list if even the best chunk is further away than
    MAX_DISTANCE, so that the question can be refused without calling Gemini.
    """
    results = get_vector_store().similarity_search_with_score(question, k=k)
    chunks = [
        {
            "text": document.page_content,
            "source": document.metadata["source"],
            "distance": float(distance),
        }
        for document, distance in results
    ]

    if not chunks or chunks[0]["distance"] > MAX_DISTANCE:
        return []
    return chunks
