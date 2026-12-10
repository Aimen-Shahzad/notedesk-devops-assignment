# NoteDesk

NoteDesk is a Flask + PostgreSQL course reading tracker deployed through a Jenkins declarative CI/CD pipeline on AWS EC2.

## Student Information
- **Name:** Aimen Shahzad
- **Registration Number:** FA23-BSE-111
- **Course:** CSC336 – Parallel and Distributed Computing (DevOps)

## Pipeline Stages
1. **Code Linting:** Runs Ruff inside a clean Python container against the checked-out repository.
2. **Code Build:** Installs pinned dependencies, runs `pip check`, compiles `app.py`, and verifies Flask routes.
3. **Containerized Deployment:** Builds the Flask + Gunicorn image, starts PostgreSQL and the web app via Docker Compose, and verifies `/health`.
4. **Containerized Selenium Testing:** Builds a separate Chromium + Selenium + pytest image, runs three automated functional tests against `http://app:8000`, generates `reports/report.xml`, publishes JUnit results, and archives the artifact.
5. **Email Notification:** Sends build number, status, build URL, and `reports/report.xml` via Gmail SMTP on both SUCCESS and FAILURE.
