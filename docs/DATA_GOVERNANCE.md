# Data governance

## Data categories

- **Prompt:** user-provided research input.
- **Observation:** attributable provider output and policy snapshot.
- **Claim candidate:** a sentence extracted from an observation; not a verified fact.
- **Evidence link:** a URL attributed to the observation that mentioned it.
- **Curated completion:** final reviewer-authored training target.
- **Manifest:** source IDs, provider/model IDs, policy state, license reference, review event, dataset hash, and experiment settings.

## Minimization and retention

Do not send personal, confidential, regulated, or sensitive data to third-party models. Store only what the experiment needs. Establish a retention period before production use, restrict database access, and delete data when no longer required. Avoid logging prompts and provider outputs in application logs.

## Knowledge and evidence handling

Semantic grouping and contradiction detection are heuristic discovery tools. They can miss contradictions, group unrelated statements, or incorrectly flag compatible claims. A contradiction candidate never selects which teacher is right. A human reviewer must inspect the underlying observations and sources.

Source URL verification is a reachability check, not source validation. CILA rejects local/private-network addresses and does not follow redirects, but a reachable website can still be inaccurate, outdated, irrelevant, or malicious. Do not treat a successful HTTP status as evidence that a claim is true.

## Dataset publication gate

A public dataset release requires: verified source permissions, documented dataset composition, PII review, removal of private data, a dataset card, reproducible export hash, and a license compatible with redistribution. If any source's rights are unclear, exclude those rows. CILA's export gate requires every selected observation to remain marked training-eligible.

## Reproducibility

Store an immutable experiment manifest with dataset hash, base model ID/revision, tokenizer revision, code commit, seed, package versions, hardware, hyperparameters, and benchmark revision.
