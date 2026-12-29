from __future__ import annotations
import os, httpx
from urllib.parse import urlparse
from .base import GenerationRequest, GenerationResult
from ..domain import ProviderProfile

class AnthropicMessagesProvider:
    """Native Messages adapter. Profiles should remain evaluation_only unless written permission allows otherwise."""
    def __init__(self, profile: ProviderProfile, timeout: float = 90):
        self.profile, self.timeout = profile, timeout
        parsed = urlparse(profile.base_url)
        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError("Anthropic endpoint must use HTTPS")

    async def generate(self, request: GenerationRequest) -> GenerationResult:
        key = os.getenv(self.profile.api_key_env or "", "")
        if not key:
            raise RuntimeError("Provider credential environment variable is not configured")
        headers = {"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
        body = {"model": self.profile.model, "max_tokens": self.profile.max_tokens,
                "system": request.system_prompt,
                "messages": [{"role": "user", "content": request.prompt}]}
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(self.profile.base_url.rstrip("/") + "/v1/messages", headers=headers, json=body)
            response.raise_for_status()
            data = response.json()
        text = "\n".join(x.get("text", "") for x in data.get("content", []) if x.get("type") == "text")
        if not text.strip():
            raise RuntimeError("Provider returned no text content")
        return GenerationResult(text=text.strip(), model=self.profile.model)
