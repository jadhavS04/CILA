# Hugging Face Hub publishing

The Hub supports model, dataset, and Space repositories. Model cards and dataset cards improve discoverability and explain training data, intended uses, limitations, and evaluation. See:

- https://huggingface.co/docs/hub/main/en/model-cards
- https://huggingface.co/docs/hub/datasets-cards
- https://huggingface.co/docs/huggingface_hub/main/guides/upload

## Before publishing

- Create a dedicated model or dataset repository.
- Verify every source's permission to redistribute and/or publish derivatives.
- Do not publish raw teacher API logs.
- Confirm base model license permits redistribution of adapter/weights and intended commercial or research use.
- Add the model/dataset card and exact evaluation protocol.
- Include the dataset manifest, data-processing script, and training configuration when licensing allows.
- Do not mark a model as AGI or claim benchmark rankings without credible evidence.

## Publish approved dataset

Install `pip install -e '.[hub]'`, create a dataset repository yourself, authenticate with Hugging Face CLI, then run `python scripts/publish_dataset.py --repo-id YOUR_NAMESPACE/cila-approved-data --dataset datasets/approved/train.jsonl --card hub/dataset-card-template.md`. The script uploads only the supplied file and card; you are responsible for reviewing the repository visibility and contents first.

## Model card

Use `hub/model-card-template.md` for a future student checkpoint. Fill in base model, datasets, license, training details, intended use, limitations, and evaluation results. Do not upload an untrained checkpoint or a card with invented scores.
