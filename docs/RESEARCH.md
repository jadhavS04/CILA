# Research notes and technical grounding

## What CILA is attempting

CILA investigates whether validated, complementary supervision from multiple heterogeneous teachers can improve a separately selected student model. It distinguishes three families of methods:

- **Black-box/data-centric distillation:** permitted teacher outputs become candidate training examples, after provenance and policy checks.
- **White-box/model-centric distillation:** when compatible access is granted, logits/features/representations can contribute richer signals. This is not generally possible for closed APIs.
- **On-policy/adaptive distillation:** the student generates its own prompts/rollouts and teachers provide allowed supervision. This is a later research track, not in the alpha pipeline.

## Research foundations

- Yang et al., *Survey on Knowledge Distillation for Large Language Models: Methods, Evaluation, and Application* (2024), surveys white-box and black-box LLM distillation: https://arxiv.org/abs/2407.01885
- *Knowledge distillation and dataset distillation of large language models: emerging trends, challenges, and future directions* (Artificial Intelligence Review, 2025) discusses multi-teacher complexity, teacher availability, heterogeneous architectures, and evaluation: https://doi.org/10.1007/s10462-025-11423-3
- Hugging Face TRL SFTTrainer docs describe supervised fine-tuning and prompt-completion/conversational formats: https://huggingface.co/docs/trl/en/sft_trainer
- Hugging Face PEFT docs explain adapter-based fine-tuning: https://huggingface.co/docs/transformers/peft

## Core hypotheses to test

H1. A student curated from complementary eligible teachers can improve on at least one held-out domain over the base model without unacceptable regression elsewhere.

H2. Explicit contradiction detection and human source selection improve factuality compared with majority-vote or naïve concatenation.

H3. Student-on-policy teacher supervision can improve robustness relative to offline-only synthetic demonstrations, when provider terms permit the method.

H4. Capability retention can be better measured with a balanced suite of domain tasks than aggregate score alone.

## Threats to validity

- Teacher overlap may make apparent diversity illusory.
- Synthetic data may amplify model biases and errors.
- Human reviewers may favor fluent answers over correct ones.
- Benchmarks can be contaminated or overfit.
- Teacher availability and policy permissions may change.
- Training compute and dataset scale can dominate architectural effects.

CILA does not claim AGI, emergent general intelligence, or a unified model until those claims are backed by independent, reproducible evidence.
