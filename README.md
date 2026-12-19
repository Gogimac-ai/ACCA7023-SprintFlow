# SprintFlow — Agile Task Manager and DevOps Demonstrator

A Flask-based task management application with GitHub Actions CI, Docker packaging, automated tests and Prometheus metrics.

## 1. Prerequisites
- Python 3.11 or 3.12
- Visual Studio Code
- Git
- Docker Desktop (optional, for container workflow)
- A GitHub account (for remote repository and Actions)

## 2. Run locally in VS Code

Windows PowerShell:
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:SECRET_KEY="local-development-secret-change-this"
python app.py
```

macOS/Linux:
```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export SECRET_KEY="local-development-secret-change-this"
python app.py
```
Open http://127.0.0.1:5000. Register a user, then create and manage tasks.

## 3. Run automated tests
```bash
pytest -q
```

## 4. Run with Docker Compose
```bash
docker compose up --build
```
- App: http://localhost:5000
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000
- Metrics endpoint: http://localhost:5000/metrics
- Health endpoint: http://localhost:5000/health

The Compose file starts the web app, Prometheus and Grafana. Prometheus scrapes Flask metrics. Grafana is included for dashboard configuration; add Prometheus as a data source at `http://prometheus:9090` from Grafana's container network.

## 5. Git and branching exercise
Suggested lightweight GitHub Flow:
- `main`: protected, releasable code.
- `feature/<short-name>`: one branch per backlog item.
- Open a pull request to `main`; require CI to pass before merging.
- Tag releases using semantic versions, e.g. `v1.0.0`.

Example:
```bash
git init
git add .
git commit -m "Initial SprintFlow implementation"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

## 6. CI pipeline
`.github/workflows/ci.yml` runs on pushes and pull requests. It checks out the code, installs Python dependencies, runs Pytest and builds a Docker image. To activate it, push this repository to GitHub.

## 7. Configuration and secrets
- Dependencies are pinned in `requirements.txt`.
- Runtime settings are environment variables.
- Do not commit `.env` or real credentials.
- Replace the development `SECRET_KEY` before any public deployment.
- For a production system, use PostgreSQL, HTTPS, CSRF protection, rate limiting, managed secrets and database migrations.

## 8. Monitoring
Flask metrics are exposed at `/metrics`. Prometheus configuration is in `monitoring/prometheus.yml`. Grafana is available through Compose. Create a Grafana data source pointing to `http://prometheus:9090`, then build panels for request rate, latency and HTTP status codes.

## 9. Suggested evidence for the portfolio
Capture your own screenshots/results after running the project:
1. GitHub repository and branch list.
2. A pull request with successful Actions run.
3. Pytest test summary.
4. Docker image and running containers.
5. Prometheus targets page and metrics endpoint.
6. Grafana dashboard.
7. Application dashboard and task workflow.

## 10. Important limitations and next improvements
This is an educational starter application, not a production-ready service. It uses SQLite and a simple session-based login. Before public or real-world use, add CSRF protection, stronger session controls, account recovery, rate limiting, database migrations, secure cookie settings, a production database, backup strategy and security review. The app has no role-based administration or email verification.

## 11. Assignment alignment
Use the implementation as practical evidence for the five required portfolio themes: version control, CI, configuration management, delivery/deployment and monitoring/testing. Critically justify the selected tools and compare alternatives in your own work.
