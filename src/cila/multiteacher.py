"""Dataset validation and prompt masking for human-curated multi-teacher SFT."""
from __future__ import annotations

from collections import Counter
from typing import Any


def validate_multi_teacher_rows(
    rows: list[dict[str, Any]], *, allow_single_teacher: bool = False
) -> dict[str, Any]:
    """Require reviewed, policy-eligible source provenance for every example."""
    if not rows:
        raise ValueError("The approved training dataset is empty.")

    provider_counts: Counter[str] = Counter()
    teacher_counts: list[int] = []
    for index, row in enumerate(rows, start=1):
        if not isinstance(row.get("prompt"), str) or not row["prompt"].strip():
            raise ValueError(f"Row {index}: prompt must be a non-empty string.")
        if not isinstance(row.get("completion"), str) or not row["completion"].strip():
            raise ValueError(f"Row {index}: completion must be a non-empty string.")
        metadata = row.get("metadata")
        if not isinstance(metadata, dict):
            raise ValueError(f"Row {index}: provenance metadata is required.")
        sources = metadata.get("sources")
        if not isinstance(sources, list) or not sources:
            raise ValueError(f"Row {index}: at least one eligible teacher source is required.")

        teachers: set[str] = set()
        for source in sources:
            if not isinstance(source, dict):
                raise ValueError(f"Row {index}: each source must be an object.")
            provider = source.get("provider")
            if not isinstance(provider, str) or not provider.strip():
                raise ValueError(f"Row {index}: source provider is missing.")
            if source.get("training_eligible") is not True or source.get("policy") != "allow":
                raise ValueError(
                    f"Row {index}: source {provider!r} is not marked training-eligible."
                )
            if not source.get("policy_reference") or not source.get("policy_reviewed_at"):
                raise ValueError(
                    f"Row {index}: source {provider!r} has no policy reference/review date."
                )
            teachers.add(provider)
            provider_counts[provider] += 1

        if not allow_single_teacher and len(teachers) < 2:
            raise ValueError(
                f"Row {index}: multi-teacher SFT requires at least two distinct eligible providers."
            )
        teacher_counts.append(len(teachers))

    return {
        "row_count": len(rows),
        "provider_counts": dict(sorted(provider_counts.items())),
        "minimum_teachers_per_row": min(teacher_counts),
        "maximum_teachers_per_row": max(teacher_counts),
        "multi_teacher_rows": sum(count >= 2 for count in teacher_counts),
    }


def tokenize_sft_example(
    example: dict[str, Any], tokenizer: Any, max_seq_length: int
) -> dict[str, list[int]]:
    """Tokenize prompt + curated completion and mask prompt tokens from the loss."""
    if max_seq_length < 32:
        raise ValueError("max_seq_length must be at least 32 tokens.")
    prompt = f"Question:\n{example['prompt'].strip()}\n\nAnswer:\n"
    completion = example["completion"].strip()

    prompt_ids = list(tokenizer.encode(prompt, add_special_tokens=False))
    completion_ids = list(tokenizer.encode(completion, add_special_tokens=False))
    if not completion_ids:
        raise ValueError("Completion produced no tokens.")

    bos_id = getattr(tokenizer, "bos_token_id", None)
    eos_id = getattr(tokenizer, "eos_token_id", None)
    prefix = [bos_id] if bos_id is not None else []
    suffix = [eos_id] if eos_id is not None else []
    completion_budget = max_seq_length - len(prefix) - len(suffix) - 1
    if completion_budget < 1:
        raise ValueError("max_seq_length leaves no room for completion tokens.")
    completion_ids = completion_ids[:completion_budget]
    prompt_budget = max_seq_length - len(prefix) - len(completion_ids) - len(suffix)
    # Keep the end of a long prompt, closest to its answer boundary.
    prompt_ids = prompt_ids[-prompt_budget:] if prompt_budget else []
    input_ids = prefix + prompt_ids + completion_ids + suffix
    labels = ([-100] * (len(prefix) + len(prompt_ids))) + completion_ids + suffix
    return {
        "input_ids": input_ids,
        "attention_mask": [1] * len(input_ids),
        "labels": labels,
    }
