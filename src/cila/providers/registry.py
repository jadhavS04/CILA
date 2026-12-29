from __future__ import annotations
from pathlib import Path
import yaml
from ..domain import ProviderProfile
from ..settings import settings
from .openai_compatible import OpenAICompatibleProvider
from .anthropic import AnthropicMessagesProvider
from .hf_local import HuggingFaceLocalProvider

class ProviderRegistry:
    def __init__(self, config_path: str | None = None):
        path = Path(config_path or settings.provider_config)
        if not path.exists():
            example = path.with_name("providers.example.yaml")
            if example.exists():
                path = example
            else:
                self.profiles = []
                return
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        self.profiles = [ProviderProfile(**p) for p in raw.get("providers", [])]

    def enabled(self) -> list[ProviderProfile]:
        return [p for p in self.profiles if p.enabled]

    def get(self, name: str) -> ProviderProfile:
        for profile in self.profiles:
            if profile.name == name and profile.enabled:
                return profile
        raise KeyError(f"Unknown or disabled provider: {name}")

    def create(self, profile: ProviderProfile):
        kwargs = {"timeout": settings.request_timeout_seconds}
        if profile.adapter == "openai_compatible":
            return OpenAICompatibleProvider(profile, **kwargs)
        if profile.adapter == "anthropic":
            return AnthropicMessagesProvider(profile, **kwargs)
        if profile.adapter == "hf_local":
            return HuggingFaceLocalProvider(profile, **kwargs)
        raise ValueError(f"Unsupported provider adapter: {profile.adapter}")
