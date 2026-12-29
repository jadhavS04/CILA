from cila.domain import ProviderProfile, TrainingPolicy
from cila.policy import assess_training_use

def profile(policy, reference="https://example.org/terms", reviewed="2026-01-01"):
    return ProviderProfile(name="t", adapter="openai_compatible", base_url="http://localhost:8000/v1",
        model="m", training_policy=policy, policy_reference=reference, policy_reviewed_at=reviewed)

def test_evaluation_only_never_training_eligible():
    assert not assess_training_use(profile(TrainingPolicy.EVALUATION_ONLY)).allowed

def test_unknown_permission_is_blocked():
    assert not assess_training_use(profile(TrainingPolicy.REVIEW_REQUIRED)).allowed

def test_allow_requires_evidence_and_review_date():
    assert assess_training_use(profile(TrainingPolicy.ALLOW)).allowed
    assert not assess_training_use(profile(TrainingPolicy.ALLOW, reviewed=None)).allowed
