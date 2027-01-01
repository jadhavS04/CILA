# Architecture

## System boundaries

CILA is the orchestration, knowledge governance, curation, training, and evaluation framework. It is not itself a foundation model. The first milestone is deliberately a text-only research pipeline.

### Planes

1. **Control plane:** provider registry, model metadata, configuration, policy decisions.
2. **Acquisition plane:** provider adapters query permitted API/local teachers and normalize attributed responses.
3. **Knowledge plane:** sentence-level claim extraction, semantic similarity grouping, candidate contradiction detection, and citation URL discovery.
4. **Evidence plane:** public URL reachability checks, source metadata, human review status, and claim-to-observation provenance.
5. **Governance plane:** policy eligibility, human curation, approval/rejection, and audit history.
6. **Learning plane:** export only approved prompt/completion pairs whose selected observations remain training-eligible; optional multi-teacher SFT.
7. **Evaluation plane:** held-out benchmarks, regression reporting, experiment manifest, model card, and release gates.

## Knowledge Intelligence Engine

Each successful teacher response is stored as an immutable-at-the-application-layer observation with its provider, model, policy state, and review metadata. CILA extracts sentence-sized candidate claims and derives normalized lexical features. It groups related claims using TF-IDF cosine similarity by default. An optional local SentenceTransformer can be configured for dense embeddings.

A cluster keeps an actual teacher sentence as its representative (the medoid); CILA does not fabricate a synthesized fact. Candidate contradictions are found by comparing similar claims for negation/polarity, opposite states/directions, or different numeric values. Every candidate remains pending human review. Similarity is not a confidence score and agreement is not proof.

URLs found in outputs are stored as attributed evidence links. The verifier rejects local/private-network targets, only requests standard HTTP(S) ports, does not follow redirects, and bounds time/concurrency. A reachable response proves only URL availability at that time; source authority and claim entailment remain out of scope.

## Teacher topology

- Teachers are queried independently and in parallel, not merged at the weight level.
- The orchestrator does not interpret majority agreement as truth.
- Heterogeneous teachers may use different tokenizers, context windows, safety policies, and modalities. The current common interface normalizes text outputs and provider metadata only.
- API-only teachers are black-box. Internal logits, hidden states, and parameters are unavailable unless the vendor explicitly exposes them under an applicable agreement.

## Learning data lifecycle

`configured -> queried -> attributed observations -> extracted claims -> semantic clusters/conflict candidates -> source review -> pending curation -> approved/rejected -> policy re-check -> JSONL export -> student experiment -> benchmark -> candidate release`

A reviewer must select the exact source observations used for an answer. A reviewer cannot override a provider's `deny` or `evaluation_only` status. The multi-teacher trainer requires two distinct eligible providers per row unless its explicit single-teacher override is used.

## Production scaling

The reference deployment uses FastAPI + SQLAlchemy + PostgreSQL. API inference is asynchronous; model training is a separate offline job and must not execute inside the request process. For larger deployments, add a queue/worker, object storage for large artifacts, secret manager, tenant isolation, metrics, tracing, and backup automation.
