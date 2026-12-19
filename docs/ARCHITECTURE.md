# SprintFlow architecture

```mermaid
flowchart LR
    Dev[Developer in VS Code] --> Git[Git branches]
    Git --> Repo[GitHub repository]
    Repo --> Actions[GitHub Actions]
    Actions --> Tests[Pytest]
    Actions --> Image[Docker image build]
    Image --> Deploy[Container deployment]
    Deploy --> App[Flask application]
    App --> Metrics[/metrics]
    Metrics --> Prom[Prometheus]
    Prom --> Grafana[Grafana dashboards]
```

## Main components
- Flask: HTTP routes and application logic.
- SQLite/SQLAlchemy: persistence for users and tasks.
- Git/GitHub: source control and collaboration.
- GitHub Actions: repeatable test and image-build workflow.
- Docker Compose: local multi-service environment.
- Prometheus/Grafana: metrics collection and visualisation.
