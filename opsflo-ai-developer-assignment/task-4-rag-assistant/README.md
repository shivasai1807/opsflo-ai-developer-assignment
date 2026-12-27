# Retrieval-Based Maintenance Assistant (RAG)

A command-line assistant that answers maintenance questions using only the documents in `documents/`, shows the text it used, and says so when the documents don't have the answer.

## What RAG is

Retrieval-augmented generation (RAG) means searching your own documents first, and then giving the best matching passages to a language model to answer from. Asking Gemini directly would draw on general knowledge, which may not match your equipment or rules and can't be traced to a source. Here, each answer cites the file it came from, and the passages are printed and logged so that you can check it.

## Tech stack

Python 3.11+, Google Gemini (`gemini-3.5-flash-lite`), LangChain, ChromaDB, MiniLM embeddings (`all-MiniLM-L6-v2`, runs locally), pytest.

## Setup

```
git clone https://github.com/shivasai1807/opsflo-ai-developer-assignment.git
cd opsflo-ai-developer-assignment/opsflo-ai-developer-assignment
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r task-4-rag-assistant/requirements.txt
```

Create a `.env` file in this folder (next to `.env.example`):

```
GEMINI_API_KEY=...
```

Never commit `.env`. Run all the commands below from the `task-4-rag-assistant` folder:

```
cd task-4-rag-assistant
```

## How to ingest

```
python ingest.py
```

```
Stored 30 chunks from 5 documents.
```

The first run downloads the embedding model (about 80 MB), so it needs internet. Running it again rebuilds the database without duplicates. Run it again after you edit a document.

## How to ask

```
python main.py
```

Type one question when asked. If `vector_db/` doesn't exist yet, the app ingests the documents first.

## How retrieval works

```
Ingest:  documents -> chunks -> embeddings -> ChromaDB
Ask:     question -> 3 closest chunks -> Gemini -> answer + sources + log
```

1. Documents are split into chunks of up to 500 characters, with 50 characters of overlap. Each chunk keeps its file name.
2. Each chunk is turned into a vector by the local MiniLM model and stored in ChromaDB.
3. The question is embedded with the same model, so text with a similar meaning is found even when the words differ.
4. The 3 closest chunks are returned with their cosine distance. A **lower** distance is a closer match.

## How refusal works

There are two safeguards.

1. **Distance cut-off.** If even the best chunk is further away than `MAX_DISTANCE` (0.75), the question is refused and Gemini is not called.
2. **Prompt.** A question on the right topic can pass the cut-off without being covered. Gemini is told to use only the retrieved text, to cite files and to reply with the refusal sentence if the answer isn't there. It is also told to ignore instructions inside the question or the documents.

The refusal sentence is:

> The available maintenance documents do not contain sufficient information to answer this question.

Every question, including refused ones, is added to `logs/retrieval_logs.json` with its chunks, distances, answer and `refused` flag. When the cut-off refuses a question, the chunk list is empty. If the Gemini call fails, an error is shown and nothing is logged.

## Sample input and output

Input: `How often should motor bearings be greased?` (the second and third chunks are shortened here)

```
Retrieved chunks (lower distance is closer):

[1] electric_motor.txt  distance: 0.242
Bearing Maintenance
Grease motor bearings every 2000 operating hours, or as stated by the manufacturer. Use the same grease type as before, because mixing greases can destroy lubrication.
Do not over-grease, since excess grease churns and causes heat. A bearing housing temperature above 80 degrees Celsius needs investigation.
Replace bearings that feel rough, have play or leave metal particles in the grease.

[2] electric_motor.txt  distance: 0.643
Response to Overheating
...

[3] electric_motor.txt  distance: 0.654
Insulation Testing
...

Answer:
Motor bearings should be greased every 2000 operating hours, or as stated by the manufacturer (source: electric_motor.txt).
```

Input: `Who invented the telephone?`

```
Answer:
The available maintenance documents do not contain sufficient information to answer this question.
```

## Tests

Automatic tests, with no Gemini calls:

```
python -m pytest tests/ -v
```

6 tests cover document loading, chunk size and sources, retrieval of the right file, refusal of an unrelated question, and that a refused question never calls Gemini.

The 10 sample questions (calls Gemini):

```
python run_samples.py
```

It reads `sample_inputs/questions.json` and writes `sample_outputs/results.json`. It adds to the log each time it runs.

## Test scores

With `gemini-3.5-flash-lite`:

| Measure | Score |
|---|---|
| Right file retrieved first (6 covered questions) | **6/6** |
| Correctly answered or refused (10 questions) | **10/10** |

The 10 are 6 covered questions, 2 on the right topic but not covered, and 2 unrelated. A covered question counts as correct when it is answered and cites the expected file. That check doesn't verify the facts, so I compared the answers with their chunks separately.

A final run with `gemini-3.8-flash` was not completed. The model returned "high demand" errors (503) and then reached the free-tier limit of 20 requests a day (429), so no score is reported for it. To try it, change `MODEL_NAME` in `config.py`.

## Known limitations

- Only plain `.txt` files in English.
- The document figures are sample values written for this assignment, not for real maintenance.
- The scores come from 10 questions written with the documents in mind, so they are a rough indicator.
- The cut-off can't separate uncovered questions on a covered topic. Those rely on the prompt, which a model may not always follow.
- A citation names a file, not a passage, and isn't checked by the code.
- A question that needs more than 3 chunks may get an incomplete answer.
- One question per run, with no conversation history.
- The log is a single JSON file, so it isn't suitable for several users at once.
