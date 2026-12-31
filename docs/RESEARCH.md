# Research notes

## v0.2 Knowledge Intelligence Engine

CILA v0.2 implements a first-pass claim pipeline over final teacher responses. It groups paraphrase-like statements using TF-IDF cosine by default, with an opt-in local SentenceTransformer encoder. It flags heuristic contradictions where semantically similar claims differ in polarity, direction/state, or numeric values.

The system preserves each source observation and chooses a representative original sentence rather than synthesizing a new statement. This keeps provenance inspectable and limits unsupported paraphrase generation.

## Research hypotheses to test

1. Dense embedding grouping improves recall of paraphrase clusters without unacceptable false merges.
2. The contradiction candidate rules produce useful review queues for human annotators.
3. Multi-teacher curated examples improve held-out student performance compared with a size-matched single-teacher set.
4. Provider diversity helps some domains but may hurt others when teachers share correlated failure modes.

## Experimental requirements

Use a labelled claim-pair corpus to evaluate semantic grouping and contradiction detection. Report precision, recall, F1, calibration where applicable, and human review time. For student experiments, keep train/dev/test fixed, compare against a base model and one-teacher baseline, and publish negative results. Do not use teacher agreement as a substitute for external labels or source verification.
