import uuid

from cila.storage import (
    KnowledgeRecord,
    Observation,
    Run,
)


def test_run_analysis_persists_clusters_and_discovered_sources(temp_db):
    run_id = str(uuid.uuid4())
    record_id = str(uuid.uuid4())
    first_id = str(uuid.uuid4())
    second_id = str(uuid.uuid4())
    temp_db.add_run(
        Run(id=run_id, question="Where is the Sun in relation to Earth?"),
        [
            Observation(
                id=first_id,
                run_id=run_id,
                provider="teacher-a",
                model="model-a",
                text="The Earth orbits the Sun. Source: https://example.org/astronomy",
                policy="review_required",
                training_eligible=False,
            ),
            Observation(
                id=second_id,
                run_id=run_id,
                provider="teacher-b",
                model="model-b",
                text="Earth revolves around the Sun.",
                policy="review_required",
                training_eligible=False,
            ),
        ],
        KnowledgeRecord(id=record_id, run_id=run_id),
    )

    summary = temp_db.persist_knowledge_analysis(run_id)
    analysis = temp_db.get_knowledge_analysis(run_id)
    sources = temp_db.list_evidence_sources(run_id)

    assert summary["claims"] == 2
    assert summary["clusters"] == 1
    assert analysis is not None
    assert len(analysis["clusters"]) == 1
    assert len(sources) == 1
    assert sources[0]["status"] == "pending"
    assert temp_db.get_knowledge_analysis("missing-run") is None
