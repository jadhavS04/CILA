<div align="center">

# CILA
### Collective Intelligence Learning Architecture

**A policy-aware research framework for acquiring, validating, and transferring knowledge from heterogeneous AI systems into evaluated student models.**

[![CI](https://github.com/jadhavS04/CILA/actions/workflows/ci.yml/badge.svg)](https://github.com/jadhavS04/CILA/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue)](https://www.python.org/)
[![Status](https://img.shields.io/badge/Status-Alpha-orange)](docs/ROADMAP.md)

*Many teachers. Verifiable knowledge. One evaluated student.*

</div>

> **Research status:** CILA is an early-stage framework, not a trained foundation model and not AGI. The initial release implements provider orchestration, policy-aware provenance, human curation, dataset export, an API, and a training/evaluation path. No model weights are distributed yet.

## Why CILA?

Combining model weights from unrelated proprietary systems is generally impossible and is not what CILA attempts. CILA separates three routes:

1. **Black-box knowledge acquisition:** query permitted model APIs and capture attributable outputs.
2. **White-box/open-weight research:** inspect compatible model artifacts and, where their licenses permit, run local teacher/student experiments.
3. **Capability integration:** represent text, vision, audio, video, code, and tool-use capabilities through explicit modality interfaces. The initial release executes text-only teacher runs; additional modalities are an extension point, not a claimed feature.

The framework deliberately distinguishes *evaluation-only* providers from *training-eligible* data sources. A response is not eligible for student training just because an API returned it.

## Architecture

```mermaid
flowchart TD
    A[Provider registry and model cards] --> B[Policy and license gate]
    B --> C[Teacher adapters]
    C --> D[Attributed observations]
    D --> E[Human curation and evidence review]
    E --> F[Approved, provenance-preserving dataset]
    F --> G[Student fine-tuning / distillation experiments]
    G --> H[Benchmark and regression evaluation]
    H --> I[Versioned model card and release]
    H -->|failure / regression| E
```

### Core principles

- **No fake model merging:** API text, model parameters, embeddings, and multimodal decoders are different kinds of artifacts.
- **Policy before persistence-to-training:** every teacher has a documented data-use policy. Unknown permissions default to `review_required`; restricted sources are blocked from training exports.
- **Provenance:** preserve provider, model identifier, timestamp, license/policy references, and reviewer decisions.
- **Human curation:** multi-model agreement is not proof of truth. A reviewer must supply the final training target.
- **Benchmark first:** compare a student to its base-model baseline on held-out tasks; report regressions as well as gains.
- **No hidden chain-of-thought extraction:** collect permitted final answers, not private reasoning or hidden system prompts.

## Capabilities in this release

| Area | Alpha status |
|---|---|
| OpenAI-compatible endpoints (for example local vLLM/Ollama and compatible providers) | Implemented adapter |
| Anthropic Messages API | Implemented as evaluation-only by default |
| Local Hugging Face Transformers model | Optional adapter; license gate required |
| OpenAI-compatible hosted models | Adapter available; training policy must be evaluated separately |
| Google Gemini API / visual generators | Not enabled in this starter release; provider eligibility, terms, and age requirements must be independently satisfied |
| Image/audio/video generation and perception | Modality extension interfaces and roadmap only |
| Multi-teacher evidence bundle | Implemented |
| Human-approved, policy-filtered JSONL export | Implemented |
| Student SFT/LoRA workflow | Optional training module; requires suitable hardware and compatible base model |
| Automated AGI / autonomous self-improvement | Not implemented or claimed |

Provider names and model IDs change. CILA stores them in configuration rather than hard-coding a supposed "latest" model list.

## CILA v0.2 Knowledge Intelligence Engine

CILA v0.2 adds an end-to-end knowledge analysis layer after each teacher run:

1. **Claim extraction:** break attributed teacher responses into sentence-level candidate claims.
2. **Semantic consolidation:** group related statements across providers. The default backend is deterministic TF-IDF cosine; for dense local embeddings, install the semantic extra and set `CILA_EMBEDDING_MODEL`.
3. **Contradiction candidates:** flag possible polarity, opposing-direction/state, and numeric-value disagreements. These are review candidates, not automatic truth judgements.
4. **Evidence URLs:** discover URLs in observations and run bounded HTTP reachability checks. A reachable URL is not proof that the source is authoritative or supports a claim.
5. **Multi-teacher SFT:** export only human-approved completions whose source observations remain training-eligible. The training command validates provider provenance and writes a SHA-256 experiment manifest.

Install the optional semantic backend:

```bash
pip install -e '.[semantic]'
# Set CILA_EMBEDDING_MODEL to a locally approved SentenceTransformer model ID.
```

After `POST /v1/learn`, inspect `GET /v1/runs/{run_id}/knowledge` and `GET /v1/runs/{run_id}/sources`. Use `POST /v1/runs/{run_id}/sources/verify` for bounded URL checks and `POST /v1/contradictions/{finding_id}/review` to record a human disposition. Full request/response details are in [the v0.2 API reference](docs/API.md) and [Knowledge Engine guide](docs/KNOWLEDGE_ENGINE.md).

The multi-teacher training entry point expects approved JSONL with at least two distinct eligible providers per example:

```bash
pip install -e '.[training]'
python scripts/train_student.py --model-id YOUR_LICENSE-COMPATIBLE-BASE-MODEL --dataset datasets/approved/train.jsonl --output-dir artifacts/cila-student --seed 42 --lora
```

Use `--allow-single-teacher` only when deliberately running a single-teacher comparison. The result is a candidate artifact, not a validated release. Run held-out benchmarks and regression checks before publishing. CILA v0.2 performs response-level SFT, not hidden-state or logit distillation.

## Quick start

### 1. Requirements

- Python 3.11 or 3.12
- Git
- A local model endpoint or an API provider you are eligible to use
- PostgreSQL for a shared production deployment; SQLite is supported for local experiments

### 2. Install

```bash
git clone https://github.com/jadhavS04/CILA.git
cd CILA
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e '.[dev]'
cp .env.example .env  # on Windows: Copy-Item .env.example .env
```

### 3. Configure a local OpenAI-compatible teacher

Copy `config/providers.example.yaml` to `config/providers.yaml`. Keep credentials in environment variables; never commit them. Example local endpoint profile:

```yaml
providers:
  - name: local-teacher
    adapter: openai_compatible
    enabled: true
    base_url: http://localhost:11434/v1
    model: YOUR_LOCAL_MODEL_ID
    api_key_env: LOCAL_MODEL_API_KEY
    capabilities: [text]
    training_policy: review_required
    policy_reference: https://example.invalid/model-license
    policy_reviewed_at: null
    max_tokens: 1200
```

Set `LOCAL_MODEL_API_KEY=local` in `.env` for a local server that does not require a key, then set `CILA_PROVIDER_CONFIG=config/providers.yaml`.

### 4. Run the API

```bash
uvicorn cila.api:app --host 127.0.0.1 --port 8000 --reload
```

Open `http://127.0.0.1:8000/docs` in development. The first API request is `GET /v1/providers`; then send a teacher run to `POST /v1/learn`. For the review console, install `pip install -e ".[dashboard]"` and run `streamlit run dashboard/app.py`.

### 5. Review and export

A run creates a pending knowledge record. A reviewer must choose only training-eligible source observations and enter a curated completion. The API refuses approval if any selected source is evaluation-only, denied, or still awaiting policy review. Approved records can be exported as JSONL for the optional training workflow.

## Production deployment

A Docker Compose reference stack (API + PostgreSQL) is provided. The container runs Alembic migrations before starting the API. It is a starting deployment template, not a claim that the software has undergone an independent security audit or production load test.

```bash
cp .env.example .env
# Set CILA_ENV=production, a strong CILA_API_KEY, and a PostgreSQL DATABASE_URL.
docker compose up --build -d
docker compose logs -f api
```

Before exposing it to the internet: put it behind TLS/reverse proxy, restrict network access, configure backups and retention, use a managed secret store, set CORS narrowly, review provider contracts, enable monitoring, and perform security/load testing. See [deployment guidance](docs/DEPLOYMENT.md) and [security policy](SECURITY.md).

## Student training

The `training/` directory contains a Transformers Trainer SFT entry point. Install the training extra and use an **approved dataset plus a base model whose license permits your intended use**:

```bash
pip install -e '.[training]'
python scripts/train_student.py   --model-id YOUR_LICENSE-COMPATIBLE-BASE-MODEL   --dataset datasets/approved/train.jsonl   --output-dir artifacts/cila-student-adapter
```

Hardware requirements vary sharply by model size, sequence length, quantization, and batch size. Use PEFT/LoRA or QLoRA where compatible. Do not publish a model until its training data, base-model license, evaluation results, and limitations are documented.

## Hugging Face publishing

Templates are in `hub/`. After creating a model or dataset repository and reviewing rights, upload with the Hugging Face Hub tooling. The project provides a script for **approved datasets only**; it will not upload raw teacher logs. See [Hugging Face publishing guide](docs/HUGGINGFACE.md).

## Research questions

- How should CILA combine supervision when teachers disagree or have different calibration?
- Does student-on-policy multi-teacher distillation reduce exposure bias compared with offline response imitation?
- Can we measure retention of complementary skills without catastrophic forgetting?
- How do results change across model size, token budget, domain, and teacher diversity?
- Which modalities can share a common representation, and which require specialized encoders/decoders?

See [research notes](docs/RESEARCH.md), [evaluation protocol](docs/EVALUATION.md), and [roadmap](docs/ROADMAP.md).

## Contributing

Contributions are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md), use the issue templates, and read the [Code of Conduct](CODE_OF_CONDUCT.md). Provider adapters must include policy metadata, tests, and documentation explaining the provider's data-use limits. To create and push the public GitHub repository from your own authenticated machine, review and run `scripts/publish_github.ps1` on Windows or `scripts/publish_github.sh` on macOS/Linux; see [launch checklist](docs/PROJECT_LAUNCH.md).

## Citation

If CILA informs your research, cite the project using `CITATION.cff`. Please do not cite CILA as evidence of AGI or claim that a CILA model exists until trained weights and reproducible evaluation results are released.
