from __future__ import annotations
import os, asyncio, time
from urllib.parse import urlparse
import httpx
from .base import GenerationRequest, GenerationResult
from ..domain import ProviderProfile

class OpenAICompatibleProvider:
    def __init__(self, profile: ProviderProfile, timeout: float = 90):
        self.profile, self.timeout = profile, timeout
        parsed = urlparse(profile.base_url)
        if parsed.scheme not in {"https", "http"} or not parsed.netloc or parsed.username or parsed.password:
            raise ValueError(f"Invalid provider base_url for {profile.name}")
        if parsed.scheme == "http" and parsed.hostname not in {"localhost", "127.0.0.1", "::1"}:
            raise ValueError("Non-local provider endpoints must use HTTPS")

    async def generate(self, request: GenerationRequest) -> GenerationResult:
        key = os.getenv(self.profile.api_key_env, "") if self.profile.api_key_env else ""
        headers = {"Authorization": f"Bearer {key}"} if key else {}
        base = self.profile.base_url.rstrip("/")
        url = base if base.endswith("/chat/completions") else base + "/chat/completions"
        payload = {"model": self.profile.model, "messages": [
            {"role": "system", "content": request.system_prompt},
            {"role": "user", "content": request.prompt}],
            "temperature": self.profile.temperature, "max_tokens": self.profile.max_tokens}
        last_error = None
        for attempt in range(3):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.post(url, headers=headers, json=payload)
                if response.status_code in {429, 500, 502, 503, 504} and attempt < 2:
                    await asyncio.sleep(min(2 ** attempt, 4))
                    continue
                response.raise_for_status()
                body = response.json()
                content = body["choices"][0]["message"]["content"]
                if isinstance(content, list):
                    content = "\n".join(str(x.get("text", "")) for x in content if isinstance(x, dict))
                if not isinstance(content, str) or not content.strip():
                    raise ValueError("Provider returned empty or unsupported message content")
                return GenerationResult(text=content.strip(), model=self.profile.model)
            except (httpx.HTTPError, KeyError, IndexError, ValueError) as exc:
                last_error = exc
                if attempt < 2 and isinstance(exc, httpx.HTTPError):
                    await asyncio.sleep(min(2 ** attempt, 4))
                    continue
                break
        raise RuntimeError(f"Teacher request failed for {self.profile.name}: {type(last_error).__name__}") from last_error
