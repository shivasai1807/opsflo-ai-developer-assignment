# Production improvements

## Task 1: Intelligent Maintenance Agent

- **Human review of High priority:** a person confirms High-priority and Unknown results before action is taken.
- **Login and roles:** only authorised staff can submit or view complaints.
- **Audit log:** record who submitted each complaint, the model version and any later change.
- **PostgreSQL:** replace SQLite for many users, backups and access control.
- **Larger test set:** grow beyond 10 labelled complaints and track accuracy over time.
- **Retries and monitoring:** alert on repeated API failures and rate limits.
- **Web or API interface:** let machines and apps submit complaints, not only the command line.
- **Notifications:** alert maintenance staff automatically for High priority.
