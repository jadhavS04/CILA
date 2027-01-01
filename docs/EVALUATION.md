# Evaluation protocol

## Minimum evaluation before claiming improvement

1. Freeze a base model and exact revision.
2. Freeze an approved training dataset and record its SHA-256 hash.
3. Create a held-out evaluation set that is not used for prompt design, training, or model selection.
4. Run both the base model and tuned student with identical decoding settings.
5. Report per-domain metrics, aggregate metrics, sample counts, confidence intervals where feasible, latency, throughput, and memory.
6. Inspect regressions and failure categories; do not report only the best domain.
7. Repeat across seeds when compute allows.

## Multi-teacher comparison

Compare: (a) base student, (b) student trained on one eligible teacher, (c) student trained on human-curated answers supported by multiple eligible teachers, and (d) a retrieval/ensemble baseline where relevant. Keep train/dev/test splits fixed and ensure each comparison uses compatible data volumes. CILA v0.2 implements the provenance-validated response-level SFT path; it does not implement logit or hidden-state distillation.

The generated `cila-training-manifest.json` records the dataset SHA-256, base-model ID/revision, seed, hyperparameters, runtime versions, provider counts, and release status. Treat every resulting artifact as a candidate until an independent held-out benchmark has been run.

## Metrics

Use task-specific metrics where possible (exact match, F1, execution tests, structured schema validity, retrieval recall, human preference with documented rubric). LLM-as-judge may be supplementary but must not be the only metric; judge model bias and source-use terms must be recorded.

## Baselines and claims

A benchmark score is not proof of AGI. State model size, context length, prompts, decoding, dataset provenance, compute, and limitations. Publish failed experiments and negative results when possible. Do not publish weights until base-model and dataset terms, privacy checks, and evaluation results have been reviewed.
