# Architecture

## Task 1: Intelligent Maintenance Agent

```mermaid
flowchart TD
    A[User enters complaint] --> B[Strip spaces]
    B --> C{Empty?}
    C -- Yes --> D[Show error and stop]
    C -- No --> E[classifier.py: send prompt and complaint to Gemini]
    E --> F{API call succeeded?}
    F -- No --> G[ClassificationError: show message, save nothing]
    F -- Yes --> H[Pydantic validates ComplaintResult]
    H -- Invalid --> G
    H -- Valid --> I[Print JSON]
    I --> J[database.py: save to SQLite with CHECK rules]
    J --> K[Print Saved with ID]
```

| File | Role |
|---|---|
| `config.py` | Model name and database path |
| `models.py` | Allowed output values |
| `prompt.py` | Instructions for Gemini |
| `classifier.py` | Calls Gemini and validates the result |
| `database.py` | Creates, inserts and reads records |
| `main.py` | Connects the steps |
| `api.py` | Same steps over HTTP: `POST /complaints` |

## Task 4: Retrieval-Based AI Assistant

```mermaid
flowchart TD
    subgraph Ingest["Ingest flow: python ingest.py"]
        A[documents/*.txt] --> B[document_loader.py]
        B --> C[chunking.py: 500 characters, 50 overlap]
        C --> D[embeddings.py: local MiniLM]
        D --> E[(ChromaDB in vector_db/)]
    end

    subgraph Ask["Question flow: python main.py"]
        Q[Question] --> R[retriever.py: embed and find 3 closest chunks]
        R --> S{Best distance above 0.75?}
        S -- Yes --> T[Refusal sentence, Gemini not called]
        S -- No --> U[llm_handler.py: Gemini answers from the chunks]
        U -- Call fails --> V[Show error, log nothing]
        U -- Answer or refusal --> W[retrieval_log.py: write JSON log]
        T --> W
        W --> X[main.py: print chunks and answer]
    end

    E --> R
```

| File | Role |
|---|---|
| `config.py` | Model, chunk, retrieval and path settings |
| `ingest.py` | Rebuilds the database without duplicates |
| `main.py` | Connects the question flow |
| `run_samples.py` | Runs the 10 sample questions and scores them |
