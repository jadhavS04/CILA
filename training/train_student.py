"""Optional supervised fine-tuning entry point for approved CILA JSONL data."""
from __future__ import annotations
import argparse

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-id", required=True)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--epochs", type=float, default=1.0)
    parser.add_argument("--learning-rate", type=float, default=1e-4)
    parser.add_argument("--max-seq-length", type=int, default=2048)
    parser.add_argument("--lora", action="store_true")
    args = parser.parse_args()
    try:
        from datasets import load_dataset
        from transformers import AutoTokenizer, AutoModelForCausalLM
        from trl import SFTConfig, SFTTrainer
        from peft import LoraConfig
    except ImportError as exc:
        raise SystemExit("Install training dependencies: pip install -e '.[training]'") from exc

    data = load_dataset("json", data_files=args.dataset, split="train")
    if not {"prompt", "completion"}.issubset(data.column_names):
        raise SystemExit("Dataset must contain prompt and completion columns")
    tokenizer = AutoTokenizer.from_pretrained(args.model_id, trust_remote_code=False)
    model = AutoModelForCausalLM.from_pretrained(args.model_id, trust_remote_code=False)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    config = SFTConfig(output_dir=args.output_dir, num_train_epochs=args.epochs,
        learning_rate=args.learning_rate, max_length=args.max_seq_length,
        completion_only_loss=True, logging_steps=10, save_strategy="epoch",
        report_to="none", dataset_num_proc=1)
    peft_config = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05,
                             target_modules="all-linear", task_type="CAUSAL_LM") if args.lora else None
    trainer = SFTTrainer(model=model, args=config, train_dataset=data,
                         processing_class=tokenizer, peft_config=peft_config)
    trainer.train()
    trainer.save_model(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)
    print(f"Saved candidate student artifact to {args.output_dir}; evaluate before release.")

if __name__ == "__main__": main()
