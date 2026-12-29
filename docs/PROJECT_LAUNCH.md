# Open-source launch and discoverability checklist

No project can guarantee a GitHub rank, star count, Hugging Face trending position, or download count. Aim for real utility and reproducible evidence, not artificial metrics.

## GitHub launch
- [ ] Use a clear repository name and concise description.
- [ ] Add topics: `llm`, `knowledge-distillation`, `multi-teacher`, `pytorch`, `huggingface`, `research`, `fastapi`.
- [ ] Ensure CI is green on supported Python versions.
- [ ] Complete GitHub Community Standards: README, license, code of conduct, contributing guide, and security policy.
- [ ] Publish a tagged release with changelog and tested installation instructions.
- [ ] Add reproducible end-to-end example notebooks and sanitized demo data.
- [ ] Maintain issues, respond to contributors, publish a roadmap, and document breaking changes.
- [ ] Seek independent reproduction and review; do not buy stars, forks, downloads, or fabricate usage.

## Hugging Face launch
- [ ] Publish a dataset repository only after source permissions and privacy review.
- [ ] Publish a model repository only after a trained checkpoint exists.
- [ ] Add complete model/dataset cards, correct license metadata, base model, datasets, training details, eval scores, limitations, and intended use.
- [ ] Provide a small inference demo/Space only when hardware and security are sufficient.
- [ ] Publish evaluation scripts and model revision hashes.

## Quality gates before calling a release production-ready
- [ ] Threat model and independent security review.
- [ ] Rate limits, quotas, tenant isolation, and authorization model.
- [ ] PostgreSQL migrations, backup/restore tests, and deletion/retention lifecycle.
- [ ] Provider contract and license review for every enabled profile.
- [ ] Load test with representative concurrency and provider failure modes.
- [ ] Evaluation against base model and relevant baselines.
- [ ] Reproducible model and dataset cards; signed release artifacts where applicable.

## Create and push the GitHub repository

The repository includes `scripts/publish_github.ps1` (Windows PowerShell) and `scripts/publish_github.sh` (macOS/Linux). They use GitHub CLI authentication on the developer's own machine, prompt for a Git commit identity when needed, create the public `jadhavS04/CILA` repository, and push the initial commit. Review the script before running it and make sure no local secrets or private data are present.
