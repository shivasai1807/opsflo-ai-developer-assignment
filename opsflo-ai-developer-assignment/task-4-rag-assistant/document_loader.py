"""Reads the maintenance documents from the documents folder."""

from pathlib import Path

from langchain_core.documents import Document

from config import DOCUMENTS_DIR

BASE_DIR = Path(__file__).resolve().parent


def load_documents(folder=None):
    """Return one Document for every .txt file in the documents folder."""
    folder = Path(folder) if folder else BASE_DIR / DOCUMENTS_DIR
    files = sorted(folder.glob("*.txt"))

    if not files:
        raise FileNotFoundError(
            f"No .txt files found in '{folder}'. "
            "Add at least one maintenance document and try again."
        )

    return [
        Document(
            page_content=file.read_text(encoding="utf-8"),
            metadata={"source": file.name},
        )
        for file in files
    ]
