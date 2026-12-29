# Roadmap

## v0.1 — Research framework (current alpha)
- [x] Provider-neutral adapter contract
- [x] OpenAI-compatible endpoint adapter
- [x] Anthropic Messages adapter (evaluation-only profile)
- [x] Optional local Transformers adapter
- [x] Policy-state enforcement and provenance schema
- [x] Human curation and eligible JSONL export
- [x] FastAPI, database, Docker reference, CI and docs
- [x] Optional student SFT and Hub publishing scripts
- [ ] Independent security review and end-to-end provider integration tests

## v0.2 — Dataset quality and reproducibility
- [ ] Duplicate and near-duplicate detection
- [ ] Contradiction and claim extraction pipeline with citation verification
- [ ] Evaluation suite with versioned benchmark datasets
- [ ] Dataset versioning and immutable manifests
- [ ] Provider cost/latency monitoring and retries/circuit breakers

## v0.3 — Student experiments
- [ ] Reproduce one-teacher and multi-teacher SFT baselines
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
