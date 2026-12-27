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
