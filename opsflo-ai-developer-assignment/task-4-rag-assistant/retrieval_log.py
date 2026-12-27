"""Records every question, the chunks retrieved for it and the answer."""

import json
from datetime import datetime
from pathlib import Path

from config import LOG_FILE

LOG_PATH = Path(__file__).resolve().parent / LOG_FILE


def log_query(question, chunks, answer, refused):
    """Append one entry to the JSON log, creating the folder if needed."""
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    entries = []
    if LOG_PATH.exists():
        entries = json.loads(LOG_PATH.read_text(encoding="utf-8"))

    entries.append(
        {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "question": question,
            "retrieved_chunks": [
                {
                    "source": chunk["source"],
                    "distance": round(chunk["distance"], 3),
                    "text": chunk["text"],
                }
                for chunk in chunks
            ],
            "answer": answer,
            "refused": refused,
        }
    )

    # Write to a temporary file first, so a crash can't leave half a log.
    temporary = LOG_PATH.with_suffix(".tmp")
    temporary.write_text(
        json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    temporary.replace(LOG_PATH)
