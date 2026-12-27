"""Command-line assistant: question -> chunks -> Gemini -> answer and log."""

import sys
from pathlib import Path

from config import REFUSAL_SENTENCE, VECTOR_DB_DIR
from ingest import ingest
from llm_handler import generate_answer
from retrieval_log import log_query
from retriever import retrieve_chunks

BASE_DIR = Path(__file__).resolve().parent


def ensure_database():
    """Run ingest only if the vector database doesn't exist yet."""
    if not (BASE_DIR / VECTOR_DB_DIR).exists():
        print("No vector database found. Ingesting documents...")
        ingest()


def answer_question(question):
    """Retrieve, answer and log one question.

    If Gemini fails, the error is raised and nothing is logged.
    """
    chunks = retrieve_chunks(question)
    answer = generate_answer(question, chunks)
    refused = answer == REFUSAL_SENTENCE
    log_query(question, chunks, answer, refused)
    return {"chunks": chunks, "answer": answer, "refused": refused}


def main():
    try:
        ensure_database()
        question = input("Ask a maintenance question: ").strip()
        if not question:
            print("Please type a question.")
            return 1
        result = answer_question(question)
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")
        return 1
    except Exception as error:
        print(f"Could not answer the question: {error}")
        return 1

    if result["chunks"]:
        print("\nRetrieved chunks (lower distance is closer):")
        for number, chunk in enumerate(result["chunks"], 1):
            print(f"\n[{number}] {chunk['source']}  distance: {chunk['distance']:.3f}")
            print(chunk["text"])

    print(f"\nAnswer:\n{result['answer']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
