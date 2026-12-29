from __future__ import annotations
from dataclasses import dataclass
from .domain import ProviderProfile, TrainingPolicy

@dataclass(frozen=True)
class PolicyDecision:
    allowed: bool
    state: TrainingPolicy
    reason: str

def assess_training_use(profile: ProviderProfile) -> PolicyDecision:
    state = profile.training_policy
    if state == TrainingPolicy.DENY:
        return PolicyDecision(False, state, "Provider/model use is explicitly denied by configuration.")
    if state == TrainingPolicy.EVALUATION_ONLY:
        return PolicyDecision(False, state, "Evaluation-only sources cannot supply training data, labels, rewards, or filters.")
    if state == TrainingPolicy.REVIEW_REQUIRED:
        return PolicyDecision(False, state, "Provider/model terms and license have not been approved for this training use.")
    if not profile.policy_reference or not profile.policy_reviewed_at:
        return PolicyDecision(False, state, "ALLOW requires a policy reference and a recorded review date.")
    return PolicyDecision(True, state, "Training use is explicitly enabled by operator policy review; verify scope remains applicable.")

def ensure_training_eligible(profile: ProviderProfile) -> None:
    decision = assess_training_use(profile)
    if not decision.allowed:
        raise PermissionError(f"Source '{profile.name}' is not training-eligible: {decision.reason}")
