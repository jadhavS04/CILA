from types import SimpleNamespace

from cila.knowledge import analyze_observations, extract_source_urls, split_claims


def observation(identifier: str, provider: str, text: str):
    return SimpleNamespace(id=identifier, provider=provider, text=text)


def test_paraphrased_claims_are_consolidated():
    result = analyze_observations([
        observation("obs-1", "teacher-a", "The Earth orbits the Sun."),
        observation("obs-2", "teacher-b", "Earth revolves around the Sun."),
    ])
    assert len(result.claims) == 2
    assert len(result.clusters) == 1
    assert result.clusters[0].source_observation_ids == ("obs-1", "obs-2")
    assert result.backend == "tfidf-cosine"


def test_numeric_disagreement_is_flagged_for_review():
    result = analyze_observations([
        observation("obs-1", "teacher-a", "Water freezes at 0 degrees Celsius."),
        observation("obs-2", "teacher-b", "Water freezes at 5 degrees Celsius."),
    ])
    assert any(item.finding_type == "conflicting_values" for item in result.contradictions)
    assert "not a determination" in result.contradictions[0].detail


def test_negated_claim_is_flagged_as_polarity_conflict():
    result = analyze_observations([
        observation("obs-1", "teacher-a", "The device supports offline operation."),
        observation("obs-2", "teacher-b", "The device does not support offline operation."),
    ])
    assert any(item.finding_type == "polarity" for item in result.contradictions)


def test_sentence_extraction_and_url_discovery():
    assert split_claims("A. The model has 7 layers. https://example.org/paper") == [
        "The model has 7 layers"
    ]
    assert extract_source_urls("See https://example.org/paper).") == [
        "https://example.org/paper"
    ]


def test_invalid_similarity_threshold_is_rejected():
    import pytest

    with pytest.raises(ValueError):
        analyze_observations([], similarity_threshold=0.0)
