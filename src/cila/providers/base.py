from __future__ import annotations
from typing import Protocol
from dataclasses import dataclass
from ..domain import ProviderProfile

@dataclass(frozen=True)
class GenerationRequest:
    prompt: str
    system_prompt: str = "Answer accurately. State uncertainty. Do not claim hidden reasoning."

@dataclass(frozen=True)
class GenerationResult:
    text: str
    model: str

class TeacherProvider(Protocol):
    profile: ProviderProfile
    async def generate(self, request: GenerationRequest) -> GenerationResult: ...
