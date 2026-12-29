# API reference (alpha)

All routes are prefixed with `/v1` except health endpoints.

- `GET /health/live` — process liveness.
- `GET /health/ready` — database readiness.
- `GET /v1/providers` — enabled provider names, adapters, model IDs, and policy states (no credentials).
- `POST /v1/learn` — query selected configured teachers and create a pending review record.
- `GET /v1/records` — list recent knowledge records and statuses.
- `GET /v1/records/{record_id}` — read one record and its observations.
- `POST /v1/records/{record_id}/review` — approve/reject using a curated answer and explicit training-eligible source IDs.
- `GET /v1/datasets/export` — stream approved prompt/completion JSONL; re-checks source eligibility.

Production requests require `X-API-Key`. `GET /docs` and `/openapi.json` are disabled in production mode.
