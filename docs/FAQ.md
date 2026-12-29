# FAQ

### Does CILA merge GPT, Claude, Gemini, and open models into one neural network?
No. It normalizes permitted outputs and training signals. Weight merging requires compatible architectures and access to model parameters; API-only providers do not expose those weights.

### Can every provider be used as a teacher?
No. Some providers restrict using their outputs to train competing models. CILA separates evaluation from training eligibility and blocks restricted sources from training exports.

### Is CILA already an LLM?
No. CILA is software for researching knowledge acquisition, dataset curation, fine-tuning, and evaluation. A student checkpoint must be trained and evaluated separately.

### Will it become AGI?
There is no evidence that this architecture guarantees AGI. The project measures specific capabilities and generalization.

### Can it run on a normal laptop?
The API and database can. Fine-tuning depends on model size, context length, quantization, memory, and accelerator availability. Begin with a small compatible model and use hosted compute only where appropriate.

### Can CILA become top-ranked on GitHub or Hugging Face?
No ranking can be guaranteed. Discoverability depends on usefulness, reproducible results, documentation, maintenance, community adoption, and time. Never buy stars/downloads or fake usage metrics.
