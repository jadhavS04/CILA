from __future__ import annotations
import json
from datetime import datetime, timezone
from sqlalchemy import create_engine, String, Text, DateTime, ForeignKey, Boolean, Integer, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker
from .settings import settings

class Base(DeclarativeBase): pass

class Run(Base):
    __tablename__ = "runs"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    question: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="completed")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class Observation(Base):
    __tablename__ = "observations"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("runs.id", ondelete="CASCADE"), index=True)
    provider: Mapped[str] = mapped_column(String(100), nullable=False)
    model: Mapped[str] = mapped_column(String(200), nullable=False)
    text: Mapped[str | None] = mapped_column(Text)
    error_type: Mapped[str | None] = mapped_column(String(100))
    policy: Mapped[str] = mapped_column(String(30), nullable=False)
    training_eligible: Mapped[bool] = mapped_column(Boolean, default=False)
    policy_reference: Mapped[str | None] = mapped_column(Text)
    policy_reviewed_at: Mapped[str | None] = mapped_column(String(40))
    latency_ms: Mapped[int] = mapped_column(Integer, default=0)

class KnowledgeRecord(Base):
    __tablename__ = "knowledge_records"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("runs.id", ondelete="CASCADE"), index=True)
    status: Mapped[str] = mapped_column(String(30), default="pending_review")
    curated_answer: Mapped[str | None] = mapped_column(Text)
    source_observation_ids: Mapped[str] = mapped_column(Text, default="[]")
    reviewer: Mapped[str | None] = mapped_column(String(100))
    review_note: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

engine = create_engine(settings.database_url, pool_pre_ping=True,
    connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

def init_db():
    Base.metadata.create_all(bind=engine)

def add_run(run: Run, observations: list[Observation], record: KnowledgeRecord):
    with SessionLocal.begin() as session:
        session.add(run); session.add_all(observations); session.add(record)

def get_record(record_id: str):
    with SessionLocal() as session:
        record = session.get(KnowledgeRecord, record_id)
        if not record: return None
        run = session.get(Run, record.run_id)
        observations = list(session.scalars(select(Observation).where(Observation.run_id == record.run_id)))
        return record, run, observations

def list_records(limit: int = 100):
    with SessionLocal() as session:
        rows = session.scalars(select(KnowledgeRecord).order_by(KnowledgeRecord.created_at.desc()).limit(limit)).all()
        return [{"id": r.id, "run_id": r.run_id, "status": r.status, "created_at": r.created_at.isoformat()} for r in rows]

def review_record(record_id: str, decision: str, answer: str | None, source_ids: list[str], reviewer: str, note: str | None):
    with SessionLocal.begin() as session:
        record = session.get(KnowledgeRecord, record_id)
        if record is None: return False
        observations = list(session.scalars(select(Observation).where(Observation.run_id == record.run_id)))
        by_id = {o.id: o for o in observations}
        if decision == "approve":
            if not answer or not answer.strip(): raise ValueError("A curated_answer is required for approval")
            if not source_ids: raise ValueError("At least one source observation is required")
            for oid in source_ids:
                obs = by_id.get(oid)
                if obs is None: raise ValueError(f"Unknown source observation: {oid}")
                if not obs.training_eligible:
                    raise PermissionError(f"Observation {oid} is not eligible for training")
            record.status = "approved"
            record.curated_answer = answer.strip()
            record.source_observation_ids = json.dumps(source_ids)
        else:
            record.status = "rejected"
            record.curated_answer = None
            record.source_observation_ids = "[]"
        record.reviewer = reviewer
        record.review_note = note
    return True

def approved_dataset_rows():
    with SessionLocal() as session:
        rows = session.scalars(select(KnowledgeRecord).where(KnowledgeRecord.status == "approved")).all()
        output = []
        for r in rows:
            ids = json.loads(r.source_observation_ids)
            observations = [session.get(Observation, oid) for oid in ids]
            if not observations or any(o is None or not o.training_eligible for o in observations):
                continue
            run = session.get(Run, r.run_id)
            if run is None or not r.curated_answer: continue
            output.append({"prompt": run.question, "completion": r.curated_answer,
                           "metadata": {"record_id": r.id, "run_id": r.run_id,
                             "source_observation_ids": ids,
                             "sources": [{"provider": o.provider, "model": o.model,
                                          "policy_reference": o.policy_reference,
                                          "policy_reviewed_at": o.policy_reviewed_at} for o in observations]}})
        return output
