"""Settings for the retrieval-based maintenance assistant."""

MODEL_NAME = "gemini-3.5-flash-lite"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

TOP_K = 3
# Cosine distance: a lower value means a closer match.
MAX_DISTANCE = 0.75

REFUSAL_SENTENCE = (
    "The available maintenance documents do not contain sufficient "
    "information to answer this question."
)

VECTOR_DB_DIR = "vector_db"
DOCUMENTS_DIR = "documents"
LOG_FILE = "logs/retrieval_logs.json"
