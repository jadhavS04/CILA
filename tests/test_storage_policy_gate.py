import json, uuid
import pytest
from cila.domain import TrainingPolicy
from cila.storage import Run, Observation, KnowledgeRecord

def test_evaluation_only_source_cannot_be_approved(temp_db):
    run_id, rec_id, obs_id = str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4())
    temp_db.add_run(Run(id=run_id, question="What is X?"),
        [Observation(id=obs_id, run_id=run_id, provider="p", model="m", text="answer",
         policy=TrainingPolicy.EVALUATION_ONLY.value, training_eligible=False)],
        KnowledgeRecord(id=rec_id, run_id=run_id))
    with pytest.raises(PermissionError):
        temp_db.review_record(rec_id, "approve", "Curated", [obs_id], "reviewer", None)

def test_approved_record_exports_prompt_completion(temp_db):
    run_id, rec_id, obs_id = str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4())
    temp_db.add_run(Run(id=run_id, question="What is 2+2?"),
        [Observation(id=obs_id, run_id=run_id, provider="local", model="m", text="4",
         policy="allow", training_eligible=True, policy_reference="https://example.org/license",
         policy_reviewed_at="2026-01-01")], KnowledgeRecord(id=rec_id, run_id=run_id))
    assert temp_db.review_record(rec_id, "approve", "4", [obs_id], "reviewer", None)
    rows = temp_db.approved_dataset_rows()
    assert rows[0]["prompt"] == "What is 2+2?"
    assert rows[0]["completion"] == "4"
