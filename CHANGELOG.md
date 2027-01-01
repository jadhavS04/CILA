# Changelog

All notable changes to CILA are documented here.

## [0.2.0] - 2027-01-01
- Added multi-teacher claim extraction and semantic consolidation with deterministic TF-IDF fallback and optional SentenceTransformer embeddings.
- Added heuristic contradiction candidates for polarity, opposing directions, and conflicting numeric values, with reviewer disposition.
- Added attributed evidence URL discovery and bounded public-URL reachability checks with private-network blocking.
- Added PostgreSQL-compatible Alembic migration for clusters, claims, conflict findings, and evidence-source checks.
- Added provenance-validated multi-teacher SFT, prompt-loss masking, deterministic seeds, and SHA-256 training manifests.
- Added APIs and tests for knowledge analysis, source checks, and conflict review.

## [0.1.0] - Initial alpha
- Initial policy-aware provider orchestration and provenance model.
- Human-curated knowledge records and eligibility-filtered JSONL export.
- FastAPI service, SQLAlchemy persistence, Docker Compose reference stack.
- Optional student fine-tuning and Hugging Face publishing utilities.
