# Provider and training-use policy

This document is a software safety control, not legal advice. Terms vary by product, API, account plan, jurisdiction, and date. Re-check official terms before every experiment or release.

## Policy states

| State | Query provider | Store for diagnostics | Use in student training, rewards, filtering, or labels |
|---|---:|---:|---:|
| `allow` | Yes | Yes, subject to retention | Yes, only with a recorded policy reference and reviewer approval |
| `evaluation_only` | Yes | Yes, if permitted | **No** |
| `review_required` | Disabled until explicitly reviewed/configured | No by default | **No** |
| `deny` | No | No | **No** |

CILA's policy state is a conservative project control, not a substitute for the provider's contract. `allow` requires a human to record an applicable official policy/license reference and review date. A URL by itself does not establish permission.

## Important restrictions to account for

- OpenAI's current Usage Policies prohibit using OpenAI models or outputs to generate, prepare, select, or supply training material/signals for models intended as alternatives or substitutes for OpenAI services. CILA therefore marks OpenAI profiles `evaluation_only` by default and excludes their outputs from training datasets, rewards, labels, and selection signals unless an applicable written agreement expressly permits the specific use: https://openai.com/policies/usage-policies/
- Anthropic's commercial-use guidance says customers may not use Claude outputs to train competing models without written permission. CILA defaults Anthropic to `evaluation_only`: https://support.claude.com/en/articles/12326764-can-i-use-my-outputs-to-train-an-ai-model
- Gemini API Additional Terms prohibit using the service to develop models that compete with Gemini and set an age requirement for API use. This starter project does not implement a Gemini API adapter. Review current terms and eligibility directly before any integration: https://ai.google.dev/gemini-api/terms
- Mistral, DeepSeek, Groq, OpenRouter, and other providers have distinct terms and may route to third-party models. Review both the inference provider's terms and the underlying model's license; do not assume one provider's permission covers another model.
- Hugging Face is a model/dataset hosting ecosystem, not a blanket license. Review the exact model card, LICENSE file, dataset card, and any gated-use conditions for every selected artifact.

## Required provenance fields

For a training-eligible teacher observation, capture provider, model ID, model revision/version when available, retrieval timestamp, official policy/license URL, reviewed date, permission state, reviewer, and intended task. Keep a dataset manifest alongside any export.

## Never do these

- Do not reverse-engineer proprietary model weights or extract hidden reasoning.
- Do not route a prohibited source's output into a student dataset indirectly through a judge, reward, preference label, ranking, correction, or filtering step.
- Do not treat public availability as proof of training permission.
- Do not upload private prompts, user data, raw teacher logs, or unreviewed records to a public Hub dataset.
