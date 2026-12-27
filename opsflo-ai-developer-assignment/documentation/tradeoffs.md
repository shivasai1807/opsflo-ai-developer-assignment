# Trade-offs

## Task 1: Intelligent Maintenance Agent

### Gemini or keyword rules

| | Gemini | Keyword rules |
|---|---|---|
| Handles new wording | Yes | Only words in the list |
| Predictable | Mostly; may vary between runs | Always the same |
| Cost and speed | API call, small cost and delay | Free and instant |
| Explains its answer | Gives a reason | Needs extra work |

**Chosen:** Gemini, because complaints are free text. Pydantic and database `CHECK` rules limit the output to allowed values, which reduces the risk of an unpredictable model.

### SQLite or PostgreSQL

| | SQLite | PostgreSQL |
|---|---|---|
| Setup | None, one file | Needs a server |
| Many users | Limited | Designed for it |
| Fits this task | Yes | More than needed |

**Chosen:** SQLite for a simple, single-user assignment. PostgreSQL would be the move for production (see `production_improvements.md`).

## Task 4: Retrieval-Based AI Assistant

### Local MiniLM or Gemini embeddings

| | MiniLM (local) | Gemini embeddings |
|---|---|---|
| Cost and quota | Free, no API calls | Uses API quota |
| Works offline | Yes, after the first download | No |
| Accuracy | Enough for short English documents | Might be more accurate |

**Chosen:** MiniLM. It keeps document text on the computer at the embedding step, and only the retrieved chunks and the question go to Gemini.

### ChromaDB or pgvector

| | ChromaDB | pgvector |
|---|---|---|
| Setup | No server, one folder | Needs PostgreSQL |
| Scale and access control | Limited here | Better |

**Chosen:** ChromaDB, because 5 documents don't justify a server.

### Chunk size 500, overlap 50

Smaller chunks match a question more precisely but can lose context. Larger chunks keep context but mix topics. At 500 characters, one section of these documents fits in one chunk. The document sections were kept short to suit this, so the overlap is only a fallback for longer text.

### Distance cut-off 0.75

A lower cut-off refuses more questions, including real ones. A higher one lets more unrelated questions reach Gemini. In 10 trial questions, covered ones scored 0.18 to 0.39, uncovered ones on the same topic 0.47 and 0.62, and unrelated ones about 0.87. The cut-off stops only unrelated questions, so the prompt handles the uncovered ones. Ten questions are a small sample.
