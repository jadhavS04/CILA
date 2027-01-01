# CILA Knowledge Intelligence Engine (v0.2)

## Purpose

The engine turns heterogeneous teacher responses into a reviewable evidence map. It does not treat model agreement as truth, fabricate a merged answer, or promote observations into training data automatically.

## Processing flow

1. The acquisition service stores each teacher response as an attributed observation with provider, model, policy state, and latency.
2. The claim extractor splits the text into sentence-sized candidates and removes URLs before linguistic analysis.
3. The semantic grouper normalizes words, applies lightweight canonical forms, and compares TF-IDF weighted vectors. Similar claims are grouped, with a source sentence selected as the representative medoid.
4. The optional dense backend can be enabled with `CILA_EMBEDDING_MODEL` after installing `pip install -e '.[semantic]'`. The model runs locally; CILA does not send prompts to an embedding SaaS as part of this feature.
5. The contradiction detector compares claims that are similar in topic and flags polarity changes, opposing states/directions, or different numeric values.
6. URLs in the original teacher observations are stored as evidence links and can be checked by the reachability verifier.
7. A human reviewer inspects original observations and sources, records a disposition for contradiction candidates, and separately curates the final completion for training.

## Interpretation

The default TF-IDF backend is deterministic and offline, but it is lexical rather than a deep language-understanding model. A configured SentenceTransformer backend uses dense embeddings to improve paraphrase grouping. Both backends can make false merges and false splits. Similarity and cluster cohesion are not probabilities of correctness.

Contradiction findings are candidate conflicts, not fact-checks. A numeric mismatch could be explained by different dates, units, jurisdictions, or experimental conditions. The API does not choose a winning teacher.

## Evidence URL checks

The verifier only accepts HTTP(S) and standard web ports, rejects local/internal and non-public IP targets, limits concurrent checks, uses bounded timeouts, and does not follow redirects. A successful response indicates only that the URL responded at check time. The checker does not download a full page, parse its content, determine publisher authority, validate publication dates, or prove entailment between a source and a claim.

## API

- `GET /v1/runs/{run_id}/knowledge`
- `GET /v1/runs/{run_id}/sources`
- `POST /v1/runs/{run_id}/sources/verify`
- `POST /v1/contradictions/{finding_id}/review`

The source-check endpoint processes at most 50 links per request, with three concurrent checks. A URL that needs a redirect is returned as `redirect`; the destination is not followed automatically.

## Multi-teacher student training

The exporter emits one human-curated completion per approved knowledge record plus the exact eligible teacher-source provenance used during review. The default trainer requires at least two distinct eligible providers for every example. It revalidates the policy snapshot in the JSONL before tokenization, masks prompt tokens from the causal-language-model loss, fixes the random seed, and records a SHA-256 hash and runtime/model configuration in `cila-training-manifest.json`.

This is response-level supervised fine-tuning. It is not model-weight merging, logits distillation, or hidden-state distillation. Such methods require compatible model architectures and access to the relevant internal signals.

## Current gaps

- Semantic similarity needs evaluation against a labelled paraphrase dataset for the target domains.
- Contradiction candidate precision/recall has not yet been benchmarked.
- Citation-content entailment and publisher-authority assessment are not implemented.
- Dataset versioning, immutable release snapshots, and held-out benchmark suites remain future work.
