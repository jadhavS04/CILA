# Architecture

## System boundaries

CILA is the orchestration, data governance, curation, training, and evaluation framework. It is not itself a foundation model. The first milestone is deliberately a text-only research pipeline.

### Planes

1. **Control plane:** provider registry, model metadata, configuration, policy decisions.
2. **Acquisition plane:** adapters query API/local teacher models and normalize responses.
3. **Governance plane:** provenance, license/policy gate, review and audit history.
4. **Learning plane:** export approved prompt/completion pairs; fine-tune an open-weight student with optional PEFT.
5. **Evaluation plane:** held-out benchmark, regression reporting, model card and release artifacts.

## Teacher topology

- Teachers are queried independently and in parallel, not merged at the weight level.
- The orchestrator does not interpret majority agreement as truth.
- Heterogeneous teachers may use different tokenizers, context windows, safety policies, and modalities. The common interface normalizes metadata and text outputs only.
- API-only teachers are black-box. Internal logits, hidden states, and parameters are unavailable unless the vendor explicitly exposes them under an applicable agreement.

## Learning data lifecycle

`configured -> queried -> observation stored with policy snapshot -> pending curation -> reviewed -> approved/rejected -> policy re-check -> JSONL export -> experiment -> benchmark -> candidate release`

An approved answer must name the exact source observations used. The export layer re-checks current training eligibility. A reviewer cannot override a provider's `deny` or `evaluation_only` status.

## Production scaling

The reference deployment uses FastAPI + SQLAlchemy + PostgreSQL. API inference is asynchronous; model training is a separate offline job and must not execute inside the request process. For larger deployments, add a queue/worker, object storage for large artifacts, secret manager, tenant isolation, metrics, tracing, and backup automation.
