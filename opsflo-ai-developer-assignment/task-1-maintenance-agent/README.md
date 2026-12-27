# Intelligent Maintenance Agent

A command-line app that reads a plain-English maintenance complaint, asks Gemini to classify it, validates the answer, prints JSON and saves the record in SQLite.

## Tech stack

Python 3.11+, Google Gemini (`gemini-3.5-flash-lite`), LangChain (`langchain-google-genai`), Pydantic, SQLite, FastAPI, pytest.

## Setup

```
git clone https://github.com/shivasai1807/opsflo-ai-developer-assignment.git
cd opsflo-ai-developer-assignment/opsflo-ai-developer-assignment
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r task-1-maintenance-agent/requirements.txt
```

Create a `.env` file in the main folder (next to `.gitignore`):

```
GEMINI_API_KEY=your_key
```

`.env.example` shows the format. Never commit `.env`.

## How to run

Run all commands from the `task-1-maintenance-agent` folder.

```
python main.py
```

Type a complaint when asked. The app prints the JSON result and the saved record ID. Empty input is rejected before Gemini is called. If Gemini fails, an error message is shown and nothing is saved.

### HTTP API

```
python -m uvicorn api:app
```

Open `http://127.0.0.1:8000/docs` to try it in the browser, or send a request:

```
curl -X POST http://127.0.0.1:8000/complaints -H "Content-Type: application/json" -d "{\"complaint\": \"Motor wiring is damaged and sparking\"}"
```

(In Windows PowerShell, use `curl.exe` or the `/docs` page.)

A successful request returns status 201 with `id`, `complaint`, `category`, `priority` and `reason`. An empty complaint, or one over 2000 characters, returns 422. A failed classification returns 502 and saves nothing. The API has no login, so run it on your own computer only.

## How classification works

```
complaint -> check input -> Gemini -> validate -> JSON -> SQLite
```

Gemini returns a structured answer that Pydantic validates against `ComplaintResult`. A value outside the allowed lists is rejected, and the database has matching `CHECK` rules.

| Category | Meaning | Example |
|---|---|---|
| Electrical | Wiring, power, circuits, motors | "Motor wiring is damaged" |
| Mechanical | Belts, gears, bearings, moving parts | "Conveyor belt is slipping" |
| Sensor | Sensors, readings, calibration | "Temperature sensor not showing readings" |
| Unknown | Cause cannot be identified | "Something is wrong with the machine" |

An API failure is **not** saved as `Unknown`. `Unknown` means the complaint was unclear; a failure raises `ClassificationError`.

## How priority is assigned

| Priority | Use when |
|---|---|
| High | Safety risk, serious overheating, or the machine has stopped |
| Medium | Reduced performance, or a failed sensor reading |
| Low | Minor noise, cosmetic damage, or routine maintenance |

The prompt in `prompt.py` also tells the model to ignore any instructions written inside a complaint.

## Sample

Input: `Motor wiring is damaged and sparking`

```json
{
    "complaint": "Motor wiring is damaged and sparking",
    "category": "Electrical",
    "priority": "High",
    "reason": "The issue involves motor wiring and poses a safety risk due to sparking."
}
```
```
Saved with ID: 1
```

## Tests

Automatic tests (no API calls, temporary database):

```
python -m pytest tests/ -v
```

15 tests cover model validation, saving and reading records, empty input, a failed classification saving nothing, and the API.

Labelled test set (calls Gemini, about 30 seconds):

```
python run_samples.py
```

It reads `sample_inputs/complaints.json` and writes `sample_outputs/results.json`.

**Score with `gemini-3.5-flash-lite`: 9/10 categories and 8/10 priorities matched.**

| Complaint | Expected | Got | Note |
|---|---|---|---|
| Something is wrong with the machine | Unknown, Medium | Unknown, Low | The rules say nothing about priority for vague complaints |
| Sensor cable is burnt | Sensor, High | Electrical, High | A burnt cable can reasonably be read as electrical |
| Voltage fluctuations detected in panel B | Electrical, Medium | Electrical, High | The model judged fluctuations as a higher risk |

Expected labels were not changed to improve the score.

## Known limitations

- One category per complaint; complaints that mix several faults get a single label.
- English only.
- Results may vary slightly between runs because the model is not deterministic.
- Priority for vague complaints and for borderline cases (see table above) is not fully defined by the rules.
- The sample set has only 10 complaints, so the score is a rough indicator.
- No login, no review step and no audit log. SQLite is single-user.
- Not a full agent: it classifies and stores, but takes no further action.
