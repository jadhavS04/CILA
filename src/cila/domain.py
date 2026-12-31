from __future__ import annotations

from datetime import datetime, timezone
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class TrainingPolicy(StrEnum):
    ALLOW = "allow"
    EVALUATION_ONLY = "evaluation_only"
    REVIEW_REQUIRED = "review_required"
    DENY = "deny"


class ProviderProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=80)
    adapter: str
    enabled: bool = False
    base_url: str
    model: str
    api_key_env: str | None = None
    capabilities: list[str] = ["text"]
    training_policy: TrainingPolicy = TrainingPolicy.REVIEW_REQUIRED
    policy_reference: str | None = None
    policy_reviewed_at: str | None = None
    max_tokens: int = Field(default=1200, ge=1, le=16000)
    temperature: float = Field(default=0.2, ge=0, le=2)

    @property
    def training_eligible(self) -> bool:
        return (
            self.training_policy == TrainingPolicy.ALLOW
            and bool(self.policy_reference)
            and bool(self.policy_reviewed_at)
        )


class TeacherRequest(BaseModel):
    question: str = Field(min_length=3, max_length=12000)
    providers: list[str] | None = None


class ReviewRequest(BaseModel):
    decision: str = Field(pattern="^(approve|reject)$")
    curated_answer: str | None = Field(default=None, max_length=30000)
    source_observation_ids: list[str] = []
    reviewer: str = Field(min_length=2, max_length=100)
    review_note: str | None = Field(default=None, max_length=2000)


class ContradictionReviewRequest(BaseModel):
    decision: str = Field(pattern="^(confirm_conflict|dismiss)$")
    reviewer: str = Field(min_length=2, max_length=100)
    review_note: str | None = Field(default=None, max_length=2000)


class ProviderOutput(BaseModel):
    provider: str
    model: str
    text: str | None = None
    error: str | None = None
    policy: TrainingPolicy
    training_eligible: bool
    latency_ms: int
    capabilities: list[str]


class LearnResponse(BaseModel):
    run_id: str
    record_id: str
    status: str
    outputs: list[ProviderOutput]
    claims_extracted: int = 0
    clusters_created: int = 0
    contradictions_found: int = 0
    sources_discovered: int = 0
    similarity_backend: str = "tfidf-cosine"
    warning: str = (
        "Teacher agreement is not proof of correctness. Review claims and sources independently."
    )


def utcnow() -> datetime:
    return datetime.now(timezone.utc)
