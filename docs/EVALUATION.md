# Evaluation protocol

## Minimum evaluation before claiming improvement

1. Freeze a base model and revision.
2. Freeze an approved training dataset and record its SHA-256 hash.
3. Create a held-out evaluation set that is not used for prompt design, training, or model selection.
4. Run both the base model and the tuned student with identical decoding settings.
5. Report per-domain metrics, aggregate metrics, sample counts, confidence intervals where feasible, latency, throughput, and memory.
6. Inspect regressions and failure categories; do not report only the best domain.
7. Repeat across seeds when compute allows.

## Metrics

Use task-specific metrics where possible (exact match, F1, execution tests, structured schema validity, retrieval recall, human preference with documented rubric). LLM-as-judge may be supplementary but must not be the only metric; judge model bias and source-use terms must be recorded.

## Baselines

Compare: (a) base student, (b) student trained on one teacher, (c) student trained on combined eligible teacher data, and (d) a simple retrieval/ensemble baseline if relevant. Keep train/dev/test splits fixed.

## Claims

A benchmark score is not proof of AGI. State model size, context length, prompts, decoding, dataset provenance, compute, and limitations. Publish failed experiments and negative results when possible.
