# Assumptions

## Task 1: Intelligent Maintenance Agent

- Each complaint gets one main category, even if it could touch several areas.
- Complaints are written in English.
- One complaint is processed at a time from the command line.
- Gemini and an internet connection are available when the app runs.
- A valid API key is stored in `.env`.

**Label decisions**

1. A vague complaint with no identifiable cause is `Unknown`. The model must not guess a category.
2. An API failure is never stored as `Unknown`. `Unknown` means the complaint was unclear, so a failed call saves nothing.
3. Priority follows the three rules (safety or stopped = High, reduced performance or failed reading = Medium, minor = Low). Borderline cases, such as a burnt sensor cable (Sensor or Electrical), are left to the model and noted in the README.

## Task 4: Retrieval-Based AI Assistant

- The documents are self-written, based on general maintenance knowledge. Their figures are sample values, not approved site limits.
- The documents and the questions are in English.
- The retrieved documents are the source of truth. The assistant doesn't check them for errors.
- The app can't answer anything outside its knowledge base, and should refuse instead.
- ChromaDB on one computer is sufficient for this demonstration.
