# Deployment guide

## Local development

Use SQLite and a local model endpoint. Keep the API bound to loopback and avoid placing secrets in YAML or source control.

## Docker Compose reference

1. Create `.env` from `.env.example`.
2. Set `CILA_ENV=production`, `CILA_API_KEY` to a long random secret, `POSTGRES_PASSWORD` to a separate strong secret, and `CILA_DATABASE_URL` to the Compose PostgreSQL URL if running outside Compose.
3. Copy `config/providers.example.yaml` to `config/providers.yaml`; enable only reviewed providers.
4. Use a URL-safe PostgreSQL password for the sample connection string. Run `docker compose up --build -d`; the container runs `alembic upgrade head` before starting FastAPI.
5. Put a TLS reverse proxy in front of the API. Compose binds port 8000 to localhost by default.
6. Test `/health/live`, `/health/ready`, authenticated `/v1/providers`, and a provider request.

## Before production traffic

- Use a secret manager and rotate provider/API secrets.
- Restrict inbound/outbound network traffic; provider URLs must be operator-controlled.
- Set exact CORS origins; do not use wildcard origins with credentials.
- Configure automated encrypted database backups and test restores.
- Set log retention and a data deletion process.
- Add monitoring, distributed tracing, alerts, and request-level cost budgets.
- Add tenant scoping and authorization before serving multiple customers.
- Add a durable queue/worker for long-running model calls and training.
- Perform dependency, container, penetration, privacy, and load testing.

This template is not independently security-audited or certified. Production readiness depends on deployment-specific operations and testing.
