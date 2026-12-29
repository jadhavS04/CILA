# Contributing to CILA

Thanks for contributing. CILA is a research framework, so reproducibility, rights provenance, and honest reporting are as important as code quality.

## Before opening an issue
- Search existing issues and discussions.
- For security vulnerabilities, follow `SECURITY.md` instead of opening a public issue.
- For a new provider, include official API documentation, policy/terms links, supported capabilities, and a clear statement of whether outputs may be used for model training.

## Development setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e '.[dev]'
pre-commit install
pytest
ruff check .
ruff format --check .
```

## Pull request expectations
- Keep changes focused and backward-compatible where practical.
- Add tests for behavior and policy enforcement.
- Never commit API keys, personal data, raw private prompts, model weights, or unlicensed datasets.
- Document configuration changes and update the relevant docs.
- For training changes, report dataset provenance, base-model ID/license, hardware, hyperparameters, seeds, and evaluation results.
- Do not claim performance improvements without a reproducible baseline and held-out evaluation.

## Provider adapter checklist
1. Implement the shared provider protocol.
2. Add strict timeout and sanitized error handling.
3. Add model name, modalities, and policy metadata.
4. Default training eligibility to `review_required` or `evaluation_only`.
5. Add tests for success, provider errors, timeout, and policy block.
6. Document retention and data-sharing behavior from official terms.

## Commit style
Use clear imperative messages, for example `Add local Transformers teacher adapter`.
