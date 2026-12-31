# API reference (v0.2 alpha)

All routes are prefixed with `/v1` except health endpoints. Protected routes require `X-API-Key` when the API key is configured; production mode requires an API key.

## Provider acquisition and review

- `GET /health/live` — process liveness.
- `GET /health/ready` — database readiness.
- `GET /v1/providers` — provider names, adapters, model IDs, capabilities, and policy states; never returns credentials.
- `POST /v1/learn` — query enabled providers permitted by their configured policy and create a pending review record. The response includes claim, cluster, contradiction-candidate, and discovered-source counts.
- `GET /v1/records` — list recent review records.
- `GET /v1/records/{record_id}` — read the question, observations, and policy metadata for a record.
- `POST /v1/records/{record_id}/review` — approve/reject with a human-curated completion and explicit training-eligible observation IDs.
- `GET /v1/datasets/export` — stream approved prompt/completion JSONL. The export layer re-checks the training eligibility of every selected observation and includes source provenance.

## Knowledge Intelligence Engine

- `GET /v1/runs/{run_id}/knowledge` — return extracted claims grouped into semantic clusters, candidate contradictions, source/provider counts, and review status.
- `GET /v1/runs/{run_id}/sources` — list URLs discovered in teacher observations and their verification status.
- `POST /v1/runs/{run_id}/sources/verify` — perform bounded public-URL reachability checks for up to 50 discovered URLs (three concurrent checks maximum).
- `POST /v1/contradictions/{finding_id}/review` — mark a finding as `confirm_conflict` or `dismiss`, with reviewer identity and optional note.

## Example requests

Start a teacher run:

```json
{
  "question": "Explain how database indexes work.",
  "providers": ["teacher-a", "teacher-b"]
}
```

Review a contradiction candidate:

```json
{
  "decision": "confirm_conflict",
  "reviewer": "research-reviewer",
  "review_note": "Checked the cited source documents."
}
```

## Interpretation and safety limits

A semantic cluster means that the configured similarity backend found related wording; it is not a fact grouping guarantee. Contradictions are heuristic candidates and must be reviewed. URL verification checks syntax, DNS/public-network constraints, and HTTP reachability only; it does not prove that a source is authoritative or supports the associated claim. Redirects are not followed.

The optional dense embedding backend is enabled by setting `CILA_EMBEDDING_MODEL` and installing `pip install -e '.[semantic]'`. Without it, CILA uses deterministic TF-IDF cosine similarity and does not download a model.

`GET /docs` and `/openapi.json` are disabled in production mode.
