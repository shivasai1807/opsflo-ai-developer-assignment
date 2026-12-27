# Production improvements

## Task 1: Intelligent Maintenance Agent

- **Human review of High priority:** a person confirms High-priority and Unknown results before action is taken.
- **Login and roles:** only authorised staff can submit or view complaints.
- **Audit log:** record who submitted each complaint, the model version and any later change.
- **PostgreSQL:** replace SQLite for many users, backups and access control.
- **Larger test set:** grow beyond 10 labelled complaints and track accuracy over time.
- **Retries and monitoring:** alert on repeated API failures and rate limits.
- **Secure the API:** add authentication, HTTPS and rate limits to `POST /complaints` before exposing it, and build a web interface on top of it.
- **Notifications:** alert maintenance staff automatically for High priority.

## Task 4: Retrieval-Based AI Assistant

- **Better ranking:** add a reranker model to reorder the retrieved chunks.
- **Hybrid search:** combine keyword and semantic search, so that part numbers and error codes are found.
- **Document versioning:** track changes, record which version each answer used and re-ingest only changed files.
- **PDF and Word support:** load real manuals, including their tables.
- **Access control:** limit each document to the people allowed to read it.
- **Regular evaluation:** run a larger labelled question set after every change to documents, settings or model.
