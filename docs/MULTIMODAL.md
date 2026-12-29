# Multimodal capability architecture

CILA's initial executable teacher endpoint accepts text only. This document defines the extension boundary for future image, audio, video, code, and tool capabilities; it is not a claim that these modalities are already trained into one student.

## Data model

`cila.modalities.MediaAsset` records an opaque storage URI, MIME type, SHA-256 digest, license reference, and consent flag. Production implementations should use private object storage with short-lived signed URLs and must not fetch arbitrary remote URLs from user inputs.

## Capability adapters

A modality adapter must declare input and output modalities, supported model/revision, file limits, preprocessing requirements, policy state, provenance, and evaluation protocol. Examples:

- Image understanding: image input + text output.
- Image generation/editing: text/image input + image output; preserve source image rights and prompts.
- Audio transcription: audio input + text output.
- Speech generation: text input + audio output.
- Video understanding: video input + temporal text/structured output.
- Code execution: code input + sandboxed result output; never execute provider output inside the API process.

## Capability transfer is not the same as API reuse

A student may learn visual concepts from permitted image-caption pairs, but it does not thereby inherit a proprietary image generator's architecture or rendering quality. To reproduce generative capabilities, select a compatible model architecture and train/fine-tune the relevant encoders, decoders, and objectives using licensed data. API access to a black-box model cannot supply hidden weights or logits.

## Nano Banana and other proprietary multimodal services

CILA does not bundle proprietary model weights or represent that one model's API calls transfer its internal visual capability. Add an integration only after checking age eligibility, account/product terms, allowed storage, and whether outputs may be used for the exact training purpose. Some services permit inference and evaluation while restricting training a competing general-purpose model.
