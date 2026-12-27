# Task 1 requirements: Intelligent Maintenance Agent

A command-line app that reads a maintenance complaint, uses Gemini to set its category and priority, returns JSON and saves the result in SQLite.

Build steps: `task-1-implementation.md`

## 1. What OpsFlo requires

| ID | Requirement from the assignment | Done when |
|---|---|---|
| R1 | Accept a natural language complaint | You can type any sentence, and empty input is rejected |
| R2 | Classify it as Electrical, Mechanical, Sensor or Unknown | No other category can pass validation |
| R3 | Set the priority to Low, Medium or High | No other priority can pass validation |
| R4 | Return structured JSON | The app prints valid JSON with the required fields |
| R5 | Store the result in a SQL database | The saved record can be read back from SQLite |

## 2. Extra behaviour to add

These are not in the assignment. They make the project easier to trust and explain.

| ID | Behaviour |
|---|---|
| E1 | Each result has a one-sentence `reason` |
| E2 | If Gemini fails, the app shows a clear message and saves nothing |
| E3 | Unclear complaints become `Unknown`, not a guess |
| E4 | A labelled test set shows how many results matched your expectations |
| E5 | Optional, only if you have time: a FastAPI `POST /complaints` endpoint |

## 3. What you need to collect

**You do not need to download a dataset.** You only need the items below.

| Item | Who provides it | Status |
|---|---|---|
| Gemini API key | You | You have it |
| Python 3.11 or newer | You | Check with `python --version` |
| Git and an empty GitHub repository | You | To do |
| 10 to 12 test complaints with expected labels | You write them; section 6 has a starter set | To do |

Optional search, if you want realistic wording: "maintenance work order examples" or "equipment breakdown report sample". Rewrite what you find in your own words, and leave out real names and company details.

## 4. Gemini details

| Setting | Value |
|---|---|
| Model while building | `gemini-3.5-flash-lite` |
| Model for final samples | `gemini-3.8-flash` |
| Key name in `.env` | `GEMINI_API_KEY` |

- Google's [pricing page](https://ai.google.dev/gemini-api/docs/pricing) lists a free tier for both models.
- Your request limits are shown at [AI Studio rate limits](https://aistudio.google.com/rate-limit). Check them before you run the full test set.
- On the free tier, Google uses your content to improve its products. Use made-up complaints only.

## 5. Data formats

**Output JSON**

```json
{
  "complaint": "Motor wiring is damaged and sparking",
  "category": "Electrical",
  "priority": "High",
  "reason": "Damaged, sparking wiring is an electrical safety risk."
}
```

**Table `maintenance_complaints`**

| Column | Type | Notes |
|---|---|---|
| `id` | INTEGER | Primary key, set automatically |
| `complaint` | TEXT | Required |
| `category` | TEXT | Required, one of the four categories |
| `priority` | TEXT | Required, one of the three priorities |
| `reason` | TEXT | Required |
| `created_at` | DATETIME | Set automatically |

**Priority rules**

| Priority | Use it when |
|---|---|
| High | There is a safety risk, serious overheating, or the machine has stopped |
| Medium | The machine runs with reduced performance, or a reading has failed |
| Low | Minor noise, cosmetic damage or routine maintenance |

## 6. Starter test complaints

Decide the two open labels yourself and write the reason in your README.

| Complaint | Category | Priority |
|---|---|---|
| Motor wiring is damaged and sparking | Electrical | High |
| Conveyor belt is slipping and running slowly | Mechanical | Medium |
| Temperature sensor is not showing readings | Sensor | Medium |
| Slight squeak from the door hinge | Mechanical | Low |
| Control panel has no power and the line has stopped | Electrical | High |
| Something is wrong with the machine | Unknown | You decide |
| Sensor cable is burnt | You decide | High |
| Empty input | Rejected | Rejected |

Add 3 to 5 of your own.

## 7. Files to submit

- [ ] Source code, `requirements.txt` and `README.md`
- [ ] `sample_inputs/` and `sample_outputs/`
- [ ] Tests
- [ ] Task 1 sections in the shared `documentation/` files: assumptions, trade-offs, production improvements and architecture
