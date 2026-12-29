from cila.domain import ProviderProfile

def test_training_policy_defaults_to_review_required():
    p = ProviderProfile(name="x", adapter="openai_compatible", base_url="https://example.com/v1", model="m")
    assert p.training_policy.value == "review_required"
    assert not p.training_eligible
