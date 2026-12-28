# OpsFlo AI Developer Assignment

Two maintenance tools built with Python and Google Gemini, with one web app for both. This is my submission for Task 1 and Task 4. The task code is in [`opsflo-ai-developer-assignment/`](opsflo-ai-developer-assignment/).

| Task | What it does | Read |
|---|---|---|
| 1. Intelligent Maintenance Agent | Classifies a complaint by category and priority, returns JSON and saves it in SQLite. Command line and HTTP API. | [README](opsflo-ai-developer-assignment/task-1-maintenance-agent/README.md) |
| 4. Retrieval-Based Assistant (RAG) | Answers questions from maintenance documents, cites the file and refuses when the answer isn't there. | [README](opsflo-ai-developer-assignment/task-4-rag-assistant/README.md) |

Each README covers setup, how to run, tests, scores and known limitations.

## Web app

`app.py` is a Streamlit app with one tab per task:

- **Maintenance agent:** type a complaint to see its category, priority, reason and JSON result. The result is saved in SQLite.
- **Document assistant:** ask a question to see the answer and the document chunks it came from.

It uses the same code as the command-line versions. `task_loader.py` keeps the two task folders apart, because both have files named `config.py` and `main.py`.

### Run it locally

Needs Python 3.11 or newer and a [Gemini API key](https://aistudio.google.com/apikey).

```
git clone https://github.com/shivasai1807/opsflo-ai-developer-assignment.git
cd opsflo-ai-developer-assignment
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

Create a file named `.env` in the inner `opsflo-ai-developer-assignment/` folder, next to `.env.example`. Never commit it.

```
GEMINI_API_KEY=your_key
```

Then start the app:

```
streamlit run app.py
```

The first question takes longer, because the app downloads the embedding model (about 80 MB) and prepares the documents.

Run the web app tests with `python -m pytest tests`. They make no Gemini calls.

### Deploy on Streamlit Community Cloud

1. Sign in at [share.streamlit.io](https://share.streamlit.io) with GitHub and click **Create app**.
2. Choose this repository, branch `main` and main file path `app.py`.
3. Open **Advanced settings**, choose Python 3.13 and add this under **Secrets**:

   ```
   GEMINI_API_KEY = "your_key"
   ```

4. Save and deploy.

On Render, create a Python web service with build command `pip install -r requirements.txt`, start command `streamlit run app.py --server.address 0.0.0.0 --server.port $PORT`, and the environment variable `GEMINI_API_KEY`.

### Limits of the hosted app

- Saved complaints and logs are on the server's temporary disk, so they can be lost when the app restarts.
- There is no login. Every visitor shares the same Gemini quota, so a busy period can hit the free-tier limit.

## Shared documents

- [Architecture](opsflo-ai-developer-assignment/documentation/architecture.md)
- [Assumptions](opsflo-ai-developer-assignment/documentation/assumptions.md)
- [Trade-offs](opsflo-ai-developer-assignment/documentation/tradeoffs.md)
- [Production improvements](opsflo-ai-developer-assignment/documentation/production_improvements.md)
