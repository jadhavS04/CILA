"""Reproducible, policy-gated multi-teacher supervised fine-tuning."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path
from typing import Any

from training.multiteacher import tokenize_sft_example, validate_multi_teacher_rows


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError as exc:
                raise SystemExit(f"Invalid JSON on line {line_number}: {exc}") from exc
            if not isinstance(value, dict):
                raise SystemExit(f"Line {line_number} must contain a JSON object.")
            rows.append(value)
    return rows


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def package_version(name: str) -> str | None:
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fine-tune a student on human-curated, eligible multi-teacher examples."
    )
    parser.add_argument("--model-id", required=True)
    parser.add_argument("--model-revision", default=None)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--epochs", type=float, default=1.0)
    parser.add_argument("--learning-rate", type=float, default=1e-4)
    parser.add_argument("--max-seq-length", type=int, default=2048)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--gradient-accumulation-steps", type=int, default=8)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--lora", action="store_true")
    parser.add_argument("--allow-single-teacher", action="store_true")
    args = parser.parse_args()

    if args.epochs <= 0 or args.learning_rate <= 0:
        raise SystemExit("--epochs and --learning-rate must be positive.")
    if args.batch_size < 1 or args.gradient_accumulation_steps < 1:
        raise SystemExit("Batch size and gradient accumulation must be at least 1.")

    dataset_path = Path(args.dataset)
    if not dataset_path.is_file():
        raise SystemExit(f"Dataset file does not exist: {dataset_path}")
    rows = read_jsonl(dataset_path)
    try:
        provenance_summary = validate_multi_teacher_rows(
            rows, allow_single_teacher=args.allow_single_teacher
        )
    except ValueError as exc:
        raise SystemExit(f"Training data rejected: {exc}") from exc

    try:
        import torch
        from datasets import Dataset
        from transformers import (
            AutoModelForCausalLM,
            AutoTokenizer,
            DataCollatorForSeq2Seq,
            Trainer,
            TrainingArguments,
            set_seed,
        )
    except ImportError as exc:
        raise SystemExit(
            "Install the optional training dependencies with: pip install -e '.[training]'"
        ) from exc

    set_seed(args.seed)
    tokenizer = AutoTokenizer.from_pretrained(
        args.model_id,
        revision=args.model_revision,
        trust_remote_code=False,
    )
    if tokenizer.pad_token_id is None:
        if tokenizer.eos_token is None:
            raise SystemExit("Tokenizer has no pad token or EOS token; configure it explicitly.")
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        args.model_id,
        revision=args.model_revision,
        trust_remote_code=False,
    )
    if args.lora:
        try:
            from peft import LoraConfig, get_peft_model
        except ImportError as exc:
            raise SystemExit("Install PEFT with the training extra to use --lora.") from exc
        peft_config = LoraConfig(
            r=16,
            lora_alpha=32,
            lora_dropout=0.05,
            target_modules="all-linear",
            task_type="CAUSAL_LM",
        )
        model = get_peft_model(model, peft_config)

    tokenized_rows = [
        tokenize_sft_example(row, tokenizer, args.max_seq_length) for row in rows
    ]
    train_dataset = Dataset.from_list(tokenized_rows)
    use_bf16 = bool(torch.cuda.is_available() and torch.cuda.is_bf16_supported())
    use_fp16 = bool(torch.cuda.is_available() and not use_bf16)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    training_args = TrainingArguments(
        output_dir=str(output_dir),
        num_train_epochs=args.epochs,
        learning_rate=args.learning_rate,
        per_device_train_batch_size=args.batch_size,
        gradient_accumulation_steps=args.gradient_accumulation_steps,
        logging_steps=10,
        save_strategy="epoch",
        save_total_limit=2,
        report_to="none",
        seed=args.seed,
        data_seed=args.seed,
        bf16=use_bf16,
        fp16=use_fp16,
        remove_unused_columns=True,
    )
    data_collator = DataCollatorForSeq2Seq(
        tokenizer=tokenizer,
        model=model,
        label_pad_token_id=-100,
        padding=True,
    )
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        data_collator=data_collator,
    )
    trainer.train()
    trainer.save_model(str(output_dir))
    tokenizer.save_pretrained(str(output_dir))

    manifest = {
        "cila_training_format": "multi_teacher_sft_v1",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "base_model_id": args.model_id,
        "base_model_revision": args.model_revision,
        "dataset_path": dataset_path.name,
        "dataset_sha256": sha256_file(dataset_path),
        "dataset_rows": len(rows),
        "teacher_provenance": provenance_summary,
        "hyperparameters": {
            "epochs": args.epochs,
            "learning_rate": args.learning_rate,
            "max_seq_length": args.max_seq_length,
            "batch_size": args.batch_size,
            "gradient_accumulation_steps": args.gradient_accumulation_steps,
            "seed": args.seed,
            "lora": args.lora,
        },
        "runtime": {
            "python": platform.python_version(),
            "torch": package_version("torch"),
            "transformers": package_version("transformers"),
            "datasets": package_version("datasets"),
            "peft": package_version("peft"),
            "cuda_available": bool(torch.cuda.is_available()),
        },
        "release_status": "candidate_not_evaluated",
        "notes": [
            "Training examples are human-curated completions with multiple eligible teacher sources.",
            "This is response-level supervised fine-tuning, not logits or hidden-state distillation.",
            "Run held-out evaluation and regression checks before publishing model weights.",
        ],
    }
    (output_dir / "cila-training-manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(
        f"Saved candidate student artifact to {output_dir}. "
        "It has not been benchmarked or approved for release."
    )


if __name__ == "__main__":
    main()
