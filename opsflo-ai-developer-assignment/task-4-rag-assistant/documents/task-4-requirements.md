# Task 4 requirements: Retrieval-Based AI Assistant (RAG)

A command-line assistant that answers maintenance questions using only your documents, shows the text it used, and says so when the documents don't have the answer.

Build steps: `task-4-implementation.md`

## 1. What OpsFlo requires

| ID | Requirement from the assignment | Done when |
|---|---|---|
| R1 | Use a small set of maintenance documents | 5 text files on different topics are in `documents/` |
| R2 | Implement document chunking | You can print the chunks and their source file |
| R3 | Generate embeddings for the chunks | Each chunk has a vector |
| R4 | Store the embeddings in a vector database | They are still there after you restart the app |
| R5 | Retrieve relevant chunks for a query | A question returns the 3 closest chunks |
| R6 | Generate an answer strictly from the retrieved content | Answers cite a file, and uncovered questions are refused |
| R7 | Display or log the retrieved chunks | Both: printed on screen and saved in a log |

## 2. What you need to collect

| Item | Who provides it | Status |
|---|---|---|
| Gemini API key | You | You have it |
| Python 3.11 or newer | You | Check with `python --version` |
| **5 maintenance documents** | **You search for these or write them** | **To do** |
| 10 test questions | You write them from your documents | To do |
| Embedding model | Downloads automatically on the first run | Needs internet once |

### The 5 documents

The assignment allows public or self-created documents. Writing your own short files from what you read is the safest choice, because most manufacturer manuals are copyrighted.

| File | What it should cover | Search terms |
|---|---|---|
| `conveyor_belt.txt` | Inspection, belt tension, roller alignment, vibration | "conveyor belt troubleshooting guide" |
| `electric_motor.txt` | Overheating, noise, bearings, cooling | "electric motor maintenance checklist" |
| `sensors.txt` | Wrong readings, wiring, calibration interval | "temperature sensor calibration procedure" |
| `hydraulic_pump.txt` | Low pressure, leaks, filters, oil level | "hydraulic pump troubleshooting low pressure" |
| `safety.txt` | Power isolation, lockout and tagout, protective equipment | "OSHA lockout tagout procedure" |

For each document:

- Write 300 to 500 words in plain `.txt`, under clear headings.
- Include exact facts, such as "inspect every 30 days", so that you can test the answers.
- Note the pages you read in `documents/SOURCES.md`.
- Don't use private company documents, because free-tier content is used to improve Google's products.

## 3. Gemini and embeddings

| Part | Choice | Why |
|---|---|---|
| Answers, while building | `gemini-3.5-flash-lite` | Free tier |
| Answers, final samples | `gemini-3.8-flash` | Free tier, newer model |
| Embeddings | ChromaDB's built-in MiniLM model | Runs on your laptop, so it uses none of your Gemini quota |
| Vector database | ChromaDB | Local and free, with no server to run |

Check your request limits at [AI Studio rate limits](https://aistudio.google.com/rate-limit). The free models are listed on Google's [pricing page](https://ai.google.dev/gemini-api/docs/pricing).

## 4. Settings

| Setting | Start with | How to choose the final value |
|---|---|---|
| Chunk size | 500 characters | Read the chunks. Each should make sense alone |
| Chunk overlap | 50 characters | Increase it if sentences lose their context |
| Chunks retrieved | 3 | Increase it if answers miss information |
| Distance cut-off | 0.75 | Measure your own 10 questions, then adjust |

## 5. Log format

Each question adds one entry to `logs/retrieval_logs.json`:

```json
{
  "timestamp": "2026-12-27T17:30:00",
  "question": "Why is my conveyor belt shaking?",
  "retrieved_chunks": [
    {"source": "conveyor_belt.txt", "distance": 0.19, "text": "..."}
  ],
  "answer": "...",
  "refused": false
}
```

## 6. Test questions

| Type | How many | Example | Expected |
|---|---|---|---|
| Covered by the documents | 6 | Why is my conveyor belt shaking? | Answer with the right file cited |
| Right topic, not covered | 2 | What is the torque for the belt bolts? | Refuse |
| Unrelated | 2 | Who invented the telephone? | Refuse |

Check that your documents really don't cover the "not covered" questions.

## 7. Files to submit

- [ ] Source code, `requirements.txt` and `README.md`
- [ ] `documents/`, including `SOURCES.md`
- [ ] `sample_inputs/`, `sample_outputs/` and `logs/retrieval_logs.json`
- [ ] Task 4 sections in the shared `documentation/` files: assumptions, trade-offs, production improvements and architecture
