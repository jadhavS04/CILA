from __future__ import annotations
import argparse
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description="Upload a reviewed CILA dataset and card to Hugging Face Hub")
    parser.add_argument("--repo-id", required=True)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--card", default="hub/dataset-card-template.md")
    parser.add_argument("--private", action="store_true")
    args = parser.parse_args()
    try:
        from huggingface_hub import HfApi
    except ImportError as exc:
        raise SystemExit("Install Hub support: pip install -e '.[hub]'") from exc
    dataset, card = Path(args.dataset), Path(args.card)
    if not dataset.is_file() or not card.is_file(): raise SystemExit("Dataset or card file not found")
    if "raw" in dataset.parts or "private" in dataset.parts:
        raise SystemExit("Refusing to upload a path marked raw/private")
    print("WARNING: verify rights, PII, source policy eligibility, and public visibility before upload.")
    confirm = input(f"Type the exact repo ID '{args.repo_id}' to continue: ")
    if confirm != args.repo_id: raise SystemExit("Confirmation did not match; upload cancelled")
    api = HfApi()
    api.create_repo(repo_id=args.repo_id, repo_type="dataset", private=args.private, exist_ok=True)
    api.upload_file(path_or_fileobj=str(dataset), path_in_repo="data/train.jsonl",
                    repo_id=args.repo_id, repo_type="dataset", commit_message="Upload approved CILA dataset")
    api.upload_file(path_or_fileobj=str(card), path_in_repo="README.md",
                    repo_id=args.repo_id, repo_type="dataset", commit_message="Add dataset card")
    print(f"Uploaded dataset repository: https://huggingface.co/datasets/{args.repo_id}")

if __name__ == "__main__": main()
