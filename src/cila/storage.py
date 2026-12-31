from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    create_engine,
    select,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

from .settings import settings


class Base(DeclarativeBase):
    pass


class Run(Base):
    __tablename__ = "runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    question: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="completed")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )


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
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )


class KnowledgeCluster(Base):
    __tablename__ = "knowledge_clusters"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("runs.id", ondelete="CASCADE"), index=True)
    canonical_text: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_text: Mapped[str] = mapped_column(Text, nullable=False)
    claim_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    source_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    cohesion: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    similarity_backend: Mapped[str] = mapped_column(String(40), nullable=False)
    similarity_threshold: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )


class KnowledgeClaim(Base):
    __tablename__ = "knowledge_claims"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("runs.id", ondelete="CASCADE"), index=True)
    cluster_id: Mapped[str] = mapped_column(
        ForeignKey("knowledge_clusters.id", ondelete="CASCADE"), index=True
    )
    observation_id: Mapped[str] = mapped_column(
        ForeignKey("observations.id", ondelete="CASCADE"), index=True
    )
    provider: Mapped[str] = mapped_column(String(100), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_text: Mapped[str] = mapped_column(Text, nullable=False)
    polarity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    numeric_values: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    opposition_signals: Mapped[str] = mapped_column(Text, nullable=False, default="[]")


class ContradictionFinding(Base):
    __tablename__ = "contradiction_findings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("runs.id", ondelete="CASCADE"), index=True)
    left_claim_id: Mapped[str] = mapped_column(
        ForeignKey("knowledge_claims.id", ondelete="CASCADE"), index=True
    )
    right_claim_id: Mapped[str] = mapped_column(
        ForeignKey("knowledge_claims.id", ondelete="CASCADE"), index=True
    )
    finding_type: Mapped[str] = mapped_column(String(40), nullable=False)
    similarity: Mapped[float] = mapped_column(Float, nullable=False)
    detail: Mapped[str] = mapped_column(Text, nullable=False)
    review_status: Mapped[str] = mapped_column(String(30), default="pending_review")
    reviewer: Mapped[str | None] = mapped_column(String(100))
    review_note: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )


class EvidenceSource(Base):
    __tablename__ = "evidence_sources"
    __table_args__ = (
        UniqueConstraint("observation_id", "url", name="uq_evidence_observation_url"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("runs.id", ondelete="CASCADE"), index=True)
    observation_id: Mapped[str] = mapped_column(
        ForeignKey("observations.id", ondelete="CASCADE"), index=True
    )
    url: Mapped[str] = mapped_column(Text, nullable=False)
    verification_status: Mapped[str] = mapped_column(String(30), default="pending")
    http_status: Mapped[int | None] = mapped_column(Integer)
    content_type: Mapped[str | None] = mapped_column(String(200))
    detail: Mapped[str | None] = mapped_column(Text)
    checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )


engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


def add_run(run: Run, observations: list[Observation], record: KnowledgeRecord) -> None:
    with SessionLocal.begin() as session:
        session.add(run)
        session.add_all(observations)
        session.add(record)


def persist_knowledge_analysis(run_id: str) -> dict[str, int | str]:
    """Persist claim groups, conflict candidates and discovered source URLs."""
    from .knowledge import analyze_observations, extract_source_urls

    with SessionLocal.begin() as session:
        run = session.get(Run, run_id)
        if run is None:
            raise ValueError("Run not found")
        observations = list(
            session.scalars(select(Observation).where(Observation.run_id == run_id))
        )

        # Delete dependent rows before their referenced parents, making retries safe.
        old_findings = list(
            session.scalars(
                select(ContradictionFinding).where(ContradictionFinding.run_id == run_id)
            )
        )
        for finding in old_findings:
            session.delete(finding)
        old_claims = list(
            session.scalars(select(KnowledgeClaim).where(KnowledgeClaim.run_id == run_id))
        )
        for claim in old_claims:
            session.delete(claim)
        old_clusters = list(
            session.scalars(select(KnowledgeCluster).where(KnowledgeCluster.run_id == run_id))
        )
        for cluster in old_clusters:
            session.delete(cluster)
        old_sources = list(
            session.scalars(select(EvidenceSource).where(EvidenceSource.run_id == run_id))
        )
        for source in old_sources:
            session.delete(source)
        session.flush()

        analysis = analyze_observations(observations)
        cluster_by_claim: dict[str, str] = {}
        for cluster in analysis.clusters:
            session.add(KnowledgeCluster(
                id=cluster.id,
                run_id=run_id,
                canonical_text=cluster.canonical_text,
                normalized_text=cluster.normalized_text,
                claim_count=len(cluster.claim_ids),
                source_count=len(cluster.source_observation_ids),
                cohesion=cluster.cohesion,
                similarity_backend=analysis.backend,
                similarity_threshold=analysis.similarity_threshold,
            ))
            for claim_id in cluster.claim_ids:
                cluster_by_claim[claim_id] = cluster.id

        for claim in analysis.claims:
            session.add(KnowledgeClaim(
                id=claim.id,
                run_id=run_id,
                cluster_id=cluster_by_claim[claim.id],
                observation_id=claim.observation_id,
                provider=claim.provider,
                text=claim.text,
                normalized_text=claim.normalized_text,
                polarity=claim.polarity,
                numeric_values=json.dumps(claim.numbers),
                opposition_signals=json.dumps(claim.opposition_signals),
            ))

        for finding in analysis.contradictions:
            session.add(ContradictionFinding(
                id=finding.id,
                run_id=run_id,
                left_claim_id=finding.left_claim_id,
                right_claim_id=finding.right_claim_id,
                finding_type=finding.finding_type,
                similarity=finding.similarity,
                detail=finding.detail,
            ))

        source_count = 0
        for observation in observations:
            for url in extract_source_urls(observation.text)[:20]:
                session.add(EvidenceSource(
                    id=str(uuid.uuid4()),
                    run_id=run_id,
                    observation_id=observation.id,
                    url=url,
                ))
                source_count += 1

        return {
            "claims": len(analysis.claims),
            "clusters": len(analysis.clusters),
            "contradictions": len(analysis.contradictions),
            "sources": source_count,
            "backend": analysis.backend,
        }


def get_knowledge_analysis(run_id: str) -> dict[str, Any] | None:
    with SessionLocal() as session:
        if session.get(Run, run_id) is None:
            return None
        clusters = list(session.scalars(
            select(KnowledgeCluster)
            .where(KnowledgeCluster.run_id == run_id)
            .order_by(KnowledgeCluster.created_at, KnowledgeCluster.id)
        ))
        claims = list(session.scalars(
            select(KnowledgeClaim).where(KnowledgeClaim.run_id == run_id)
        ))
        findings = list(session.scalars(
            select(ContradictionFinding).where(ContradictionFinding.run_id == run_id)
        ))
        claims_by_id = {claim.id: claim for claim in claims}
        return {
            "run_id": run_id,
            "warning": (
                "Similarity groups and conflict findings are heuristic candidates. "
                "They do not establish factual correctness; review sources independently."
            ),
            "clusters": [{
                "id": cluster.id,
                "canonical_text": cluster.canonical_text,
                "claim_count": cluster.claim_count,
                "source_count": cluster.source_count,
                "cohesion": cluster.cohesion,
                "similarity_backend": cluster.similarity_backend,
                "similarity_threshold": cluster.similarity_threshold,
                "claims": [{
                    "id": claim.id,
                    "observation_id": claim.observation_id,
                    "provider": claim.provider,
                    "text": claim.text,
                } for claim in claims if claim.cluster_id == cluster.id],
            } for cluster in clusters],
            "contradictions": [{
                "id": finding.id,
                "type": finding.finding_type,
                "similarity": finding.similarity,
                "detail": finding.detail,
                "review_status": finding.review_status,
                "reviewer": finding.reviewer,
                "review_note": finding.review_note,
                "left": {
                    "id": finding.left_claim_id,
                    "text": claims_by_id[finding.left_claim_id].text,
                    "provider": claims_by_id[finding.left_claim_id].provider,
                } if finding.left_claim_id in claims_by_id else None,
                "right": {
                    "id": finding.right_claim_id,
                    "text": claims_by_id[finding.right_claim_id].text,
                    "provider": claims_by_id[finding.right_claim_id].provider,
                } if finding.right_claim_id in claims_by_id else None,
            } for finding in findings],
        }


def list_evidence_sources(run_id: str) -> list[dict[str, Any]] | None:
    with SessionLocal() as session:
        if session.get(Run, run_id) is None:
            return None
        rows = session.scalars(
            select(EvidenceSource)
            .where(EvidenceSource.run_id == run_id)
            .order_by(EvidenceSource.created_at, EvidenceSource.id)
        )
        return [{
            "id": row.id,
            "observation_id": row.observation_id,
            "url": row.url,
            "status": row.verification_status,
            "http_status": row.http_status,
            "content_type": row.content_type,
            "detail": row.detail,
            "checked_at": row.checked_at.isoformat() if row.checked_at else None,
        } for row in rows]


def update_evidence_source(source_id: str, result: Any) -> bool:
    with SessionLocal.begin() as session:
        source = session.get(EvidenceSource, source_id)
        if source is None:
            return False
        source.verification_status = result.status
        source.http_status = result.http_status
        source.content_type = result.content_type
        source.detail = result.detail
        source.checked_at = datetime.now(timezone.utc)
    return True


def review_contradiction(
    finding_id: str, decision: str, reviewer: str, note: str | None
) -> bool:
    with SessionLocal.begin() as session:
        finding = session.get(ContradictionFinding, finding_id)
        if finding is None:
            return False
        finding.review_status = (
            "confirmed_conflict" if decision == "confirm_conflict" else "dismissed"
        )
        finding.reviewer = reviewer
        finding.review_note = note
    return True


def get_record(record_id: str):
    with SessionLocal() as session:
        record = session.get(KnowledgeRecord, record_id)
        if record is None:
            return None
        run = session.get(Run, record.run_id)
        observations = list(
            session.scalars(select(Observation).where(Observation.run_id == record.run_id))
        )
        return record, run, observations


def list_records(limit: int = 100):
    with SessionLocal() as session:
        rows = session.scalars(
            select(KnowledgeRecord)
            .order_by(KnowledgeRecord.created_at.desc())
            .limit(limit)
        ).all()
        return [{
            "id": row.id,
            "run_id": row.run_id,
            "status": row.status,
            "created_at": row.created_at.isoformat(),
        } for row in rows]


def review_record(
    record_id: str,
    decision: str,
    answer: str | None,
    source_ids: list[str],
    reviewer: str,
    note: str | None,
):
    with SessionLocal.begin() as session:
        record = session.get(KnowledgeRecord, record_id)
        if record is None:
            return False
        observations = list(
            session.scalars(select(Observation).where(Observation.run_id == record.run_id))
        )
        by_id = {observation.id: observation for observation in observations}
        if decision == "approve":
            if not answer or not answer.strip():
                raise ValueError("A curated_answer is required for approval")
            if not source_ids:
                raise ValueError("At least one source observation is required")
            for observation_id in source_ids:
                observation = by_id.get(observation_id)
                if observation is None:
                    raise ValueError(f"Unknown source observation: {observation_id}")
                if not observation.training_eligible:
                    raise PermissionError(
                        f"Observation {observation_id} is not eligible for training"
                    )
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
        rows = session.scalars(
            select(KnowledgeRecord).where(KnowledgeRecord.status == "approved")
        ).all()
        output = []
        for record in rows:
            ids = json.loads(record.source_observation_ids)
            observations = [
                session.get(Observation, observation_id) for observation_id in ids
            ]
            if not observations or any(
                observation is None or not observation.training_eligible
                for observation in observations
            ):
                continue
            run = session.get(Run, record.run_id)
            if run is None or not record.curated_answer:
                continue
            sources = [{
                "provider": observation.provider,
                "model": observation.model,
                "policy": observation.policy,
                "training_eligible": observation.training_eligible,
                "policy_reference": observation.policy_reference,
                "policy_reviewed_at": observation.policy_reviewed_at,
            } for observation in observations]
            output.append({
                "prompt": run.question,
                "completion": record.curated_answer,
                "metadata": {
                    "record_id": record.id,
                    "run_id": record.run_id,
                    "source_observation_ids": ids,
                    "teacher_count": len({source["provider"] for source in sources}),
                    "sources": sources,
                    "reviewer": record.reviewer,
                },
            })
        return output
