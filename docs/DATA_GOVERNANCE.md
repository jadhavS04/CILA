# Data governance

## Data categories

- **Prompt:** user-provided research input.
- **Observation:** attributable provider output and metadata.
- **Curated completion:** final reviewer-authored training target.
- **Manifest:** source IDs, model IDs, policy state, license reference, review event, and dataset version.

## Minimization and retention

Do not send personal, confidential, regulated, or sensitive data to third-party models. Store only what the experiment needs. Establish a retention period before production use, restrict database access, and delete data when no longer required. Avoid logging prompts and provider outputs in application logs.

## Dataset publication gate

A public dataset release requires: verified source permissions, documented dataset composition, PII review, removal of private data, a dataset card, reproducible export hash, and a license compatible with redistribution. If any source's rights are unclear, exclude those rows.

## Reproducibility

Store an immutable experiment manifest with dataset hash, base model ID/revision, tokenizer revision, code commit, seed, package versions, hardware, hyperparameters, and benchmark revision.
