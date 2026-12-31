import pytest

from training.multiteacher import tokenize_sft_example, validate_multi_teacher_rows


def source(provider):
    return {
        "provider": provider,
        "model": "model-a",
        "policy": "allow",
        "training_eligible": True,
        "policy_reference": "https://example.org/terms",
        "policy_reviewed_at": "2026-12-01",
    }


def row(sources):
    return {
        "prompt": "Explain how a database index helps.",
        "completion": "An index can reduce the work needed to locate matching rows.",
        "metadata": {"sources": sources},
    }


def test_multi_teacher_dataset_requires_two_eligible_providers():
    summary = validate_multi_teacher_rows([row([source("teacher-a"), source("teacher-b")])])
    assert summary["multi_teacher_rows"] == 1
    assert summary["provider_counts"] == {"teacher-a": 1, "teacher-b": 1}


def test_single_teacher_row_is_rejected_by_default():
    with pytest.raises(ValueError, match="two distinct"):
        validate_multi_teacher_rows([row([source("teacher-a")])])


def test_evaluation_only_or_unreviewed_source_is_rejected():
    blocked = source("teacher-b")
    blocked["policy"] = "evaluation_only"
    blocked["training_eligible"] = False
    with pytest.raises(ValueError, match="not marked training-eligible"):
        validate_multi_teacher_rows([row([source("teacher-a"), blocked])])


def test_prompt_tokens_are_masked_from_training_loss():
    class FakeTokenizer:
        bos_token_id = 1
        eos_token_id = 2

        def encode(self, text, add_special_tokens=False):
            return list(range(10, 10 + len(text.split())))

    tokenized = tokenize_sft_example(
        {"prompt": "Explain indexes", "completion": "They speed up lookup."},
        FakeTokenizer(),
        max_seq_length=64,
    )
    first_target = next(i for i, value in enumerate(tokenized["labels"]) if value != -100)
    assert first_target > 0
    assert all(value == -100 for value in tokenized["labels"][:first_target])
    assert len(tokenized["input_ids"]) == len(tokenized["labels"])
    assert len(tokenized["input_ids"]) <= 64


def test_allow_single_teacher_is_explicit_opt_in():
    summary = validate_multi_teacher_rows(
        [row([source("teacher-a")])], allow_single_teacher=True
    )
    assert summary["minimum_teachers_per_row"] == 1
