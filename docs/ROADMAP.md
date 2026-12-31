# Roadmap

## v0.1 — Provider and review foundation
- [x] Provider-neutral adapter contract
- [x] OpenAI-compatible endpoint adapter
- [x] Anthropic Messages adapter (evaluation-only profile)
- [x] Optional local Transformers adapter
- [x] Policy-state enforcement and observation provenance
- [x] Human curation and training-eligible JSONL export
- [x] FastAPI, database, Docker reference, CI and documentation
- [ ] Independent security review and end-to-end provider integration tests

## v0.2 — Knowledge Intelligence Engine (alpha)
- [x] Sentence-level claim extraction from attributed teacher observations
- [x] Semantic near-duplicate grouping across teachers using deterministic TF-IDF cosine
- [x] Optional local SentenceTransformer embedding backend
- [x] Candidate contradiction detection for negation, opposing states/directions, and numeric disagreements
- [x] Human review disposition for contradiction candidates
- [x] Citation URL extraction and bounded public-URL reachability checks
- [x] API endpoints for analysis, evidence sources, source checks, and conflict review
- [x] Multi-teacher SFT data validation, prompt-loss masking, seeded Trainer workflow, and SHA-256 manifest
- [ ] Citation content/authority verification and fact-to-source entailment
- [ ] Versioned immutable dataset releases and benchmark suite
- [ ] Provider cost/latency monitoring, retries, and circuit breakers

## v0.3 — Student experiments
- [ ] Reproduce one-teacher and multi-teacher SFT baselines on a published held-out benchmark
- [ ] LoRA/QLoRA sweeps on compatible open-weight models
- [ ] Catastrophic-forgetting and cross-domain retention suite
- [ ] Experiment tracker and reproducible model cards

## v0.4 — Advanced distillation
- [ ] On-policy multi-teacher distillation research implementation
- [ ] Logit/feature distillation where model architectures and access permit
- [ ] Calibrated teacher weighting and disagreement modelling
- [ ] Continual-learning replay and regularization experiments

## v0.5 — Multimodal research
- [ ] Image/vision teacher and student adapters
- [ ] Audio perception and generation interfaces
- [ ] Video understanding and temporal data format
- [ ] Modality-specific benchmarks and license controls

## Long-term research direction
Explore whether scalable knowledge transfer and continual learning improve broad generalization. AGI is a research aspiration, not a project milestone that can be promised.
