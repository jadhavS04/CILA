# Deployment guide

CILA v0.2 adds knowledge-analysis tables and evidence URL status fields. Apply the Alembic migration before serving traffic:

```bash
alembic upgrade head
```

The Docker image runs migrations before starting Uvicorn. For an existing deployment, back up the database before upgrading and verify that the v0.2 migration completes.

## New configuration

- `CILA_SOURCE_VERIFICATION_TIMEOUT_SECONDS`: HTTP/DNS check time budget (default 8 seconds; maximum 30).
- `CILA_EMBEDDING_MODEL`: optional SentenceTransformer model ID. Leave blank to use the offline TF-IDF backend. Install the extra with `pip install -e '.[semantic]'`.
- `CILA_API_URL`: dashboard API endpoint, configured by the server operator. Defaults to `http://127.0.0.1:8000` for local development. Remote endpoints must use HTTPS; arbitrary API URLs are not accepted from dashboard visitors.

The URL verifier rejects non-public targets and does not follow redirects. Do not expose source verification as an unauthenticated endpoint. Keep API access behind TLS and an appropriate network boundary.

Training runs are offline jobs. Run them on a separate machine/worker with approved data, a base-model license compatible with the intended use, and sufficient compute. The output directory includes a candidate model artifact and `cila-training-manifest.json`; evaluate it before any publication.
