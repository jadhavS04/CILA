from __future__ import annotations
import asyncio
from .base import GenerationRequest, GenerationResult
from ..domain import ProviderProfile

class HuggingFaceLocalProvider:
    """Optional local Transformers teacher. Requires cila[local-inference]. No remote code is executed."""
    def __init__(self, profile: ProviderProfile, timeout: float = 90):
        self.profile = profile
        self._pipeline = None

    def _load(self):
        if self._pipeline is None:
            try:
                from transformers import pipeline
            except ImportError as exc:
                raise RuntimeError("Install the local-inference extra to use this adapter") from exc
            self._pipeline = pipeline("text-generation", model=self.profile.model, trust_remote_code=False)
        return self._pipeline

    def _generate_sync(self, request: GenerationRequest) -> str:
        pipe = self._load()
        prompt = f"System: {request.system_prompt}\nUser: {request.prompt}\nAssistant:"
        result = pipe(prompt, max_new_tokens=self.profile.max_tokens, do_sample=self.profile.temperature > 0,
                      temperature=max(self.profile.temperature, 0.01), return_full_text=False)
        return str(result[0]["generated_text"]).strip()

    async def generate(self, request: GenerationRequest) -> GenerationResult:
        text = await asyncio.to_thread(self._generate_sync, request)
        if not text:
            raise RuntimeError("Local model returned empty text")
        return GenerationResult(text=text, model=self.profile.model)
