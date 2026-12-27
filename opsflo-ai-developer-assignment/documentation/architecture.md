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
