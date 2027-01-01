from __future__ import annotations

import asyncio
import json
import logging
import secrets
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from .domain import (
    ContradictionReviewRequest,
    LearnResponse,
    ReviewRequest,
    TeacherRequest,
)
from .providers.registry import ProviderRegistry
from .service import execute_teacher_run
from .settings import settings
from .source_verification import verify_source_url
from .storage import (
    approved_dataset_rows,
    engine,
    get_knowledge_analysis,
    get_record,
    init_db,
    list_evidence_sources,
    list_records,
    review_contradiction,
    review_record,
    update_evidence_source,
)

logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))
logger = logging.getLogger("cila")

if settings.is_production and not settings.api_key:
    raise RuntimeError("CILA_API_KEY must be set in production")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="CILA API",
    version="0.2.0",
    lifespan=lifespan,
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None if settings.is_production else "/redoc",
    openapi_url=None if settings.is_production else "/openapi.json",
)
if settings.cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "X-API-Key"],
    )


def require_api_key(x_api_key: str | None = Header(default=None)):
    if not settings.api_key:
        if settings.is_production:
            raise HTTPException(503, "API authentication is not configured")
        return True
    if not x_api_key or not secrets.compare_digest(x_api_key, settings.api_key):
        raise HTTPException(401, "Invalid or missing API key")
    return True


@app.get("/health/live")
def live():
    return {"status": "ok"}


@app.get("/health/ready")
def ready():
    try:
        with engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")
        return {"status": "ready", "database": "ok"}
    except Exception as exc:
        logger.exception("Readiness check failed")
        raise HTTPException(503, "Database is not ready") from exc


@app.get("/v1/providers", dependencies=[Depends(require_api_key)])
def providers():
    return [{
        "name": profile.name,
        "adapter": profile.adapter,
        "model": profile.model,
        "enabled": profile.enabled,
        "capabilities": profile.capabilities,
        "training_policy": profile.training_policy.value,
        "training_eligible": profile.training_eligible,
        "policy_reference": profile.policy_reference,
    } for profile in ProviderRegistry().profiles]


@app.post("/v1/learn", response_model=LearnResponse, dependencies=[Depends(require_api_key)])
async def learn(req: TeacherRequest):
    try:
        run_id, record_id, outputs = await execute_teacher_run(req.question, req.providers)
        analysis = get_knowledge_analysis(run_id) or {"clusters": [], "contradictions": []}
        sources = list_evidence_sources(run_id) or []
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except Exception as exc:
        logger.exception("Teacher run failed")
        raise HTTPException(500, "Teacher run or knowledge analysis failed") from exc

    cluster_rows = analysis["clusters"]
    return LearnResponse(
        run_id=run_id,
        record_id=record_id,
        status="pending_review",
        outputs=outputs,
        claims_extracted=sum(cluster["claim_count"] for cluster in cluster_rows),
        clusters_created=len(cluster_rows),
        contradictions_found=len(analysis["contradictions"]),
        sources_discovered=len(sources),
        similarity_backend=(
            cluster_rows[0]["similarity_backend"] if cluster_rows else "tfidf-cosine"
        ),
    )


@app.get("/v1/records", dependencies=[Depends(require_api_key)])
def records():
    return list_records()


@app.get("/v1/records/{record_id}", dependencies=[Depends(require_api_key)])
def record_detail(record_id: str):
    result = get_record(record_id)
    if not result:
        raise HTTPException(404, "Record not found")
    record, run, observations = result
    return {
        "id": record.id,
        "run_id": record.run_id,
        "status": record.status,
        "question": run.question,
        "curated_answer": record.curated_answer,
        "source_observation_ids": json.loads(record.source_observation_ids),
        "observations": [{
            "id": observation.id,
            "provider": observation.provider,
            "model": observation.model,
            "text": observation.text,
            "error_type": observation.error_type,
            "policy": observation.policy,
            "training_eligible": observation.training_eligible,
            "latency_ms": observation.latency_ms,
        } for observation in observations],
    }


@app.get("/v1/runs/{run_id}/knowledge", dependencies=[Depends(require_api_key)])
def run_knowledge(run_id: str):
    analysis = get_knowledge_analysis(run_id)
    if analysis is None:
        raise HTTPException(404, "Run not found")
    return analysis


@app.get("/v1/runs/{run_id}/sources", dependencies=[Depends(require_api_key)])
def run_sources(run_id: str):
    sources = list_evidence_sources(run_id)
    if sources is None:
        raise HTTPException(404, "Run not found")
    return {
        "run_id": run_id,
        "sources": sources,
        "note": "Discovered links are untrusted until individually checked.",
    }


@app.post("/v1/runs/{run_id}/sources/verify", dependencies=[Depends(require_api_key)])
async def verify_run_sources(run_id: str):
    sources = list_evidence_sources(run_id)
    if sources is None:
        raise HTTPException(404, "Run not found")
    bounded_sources = sources[:50]
    semaphore = asyncio.Semaphore(3)

    async def check(source):
        async with semaphore:
            result = await verify_source_url(
                source["url"], timeout_seconds=settings.source_verification_timeout_seconds
            )
        update_evidence_source(source["id"], result)
        return {
            "source_id": source["id"],
            "url": source["url"],
            "status": result.status,
            "http_status": result.http_status,
            "content_type": result.content_type,
            "detail": result.detail,
            "checked_url": result.checked_url,
        }

    checked = await asyncio.gather(*(check(source) for source in bounded_sources))
    return {
        "run_id": run_id,
        "checked": checked,
        "skipped": max(0, len(sources) - len(bounded_sources)),
        "warning": (
            "Reachability is not source authority or claim verification. "
            "Redirects are not followed and non-public network targets are blocked."
        ),
    }


@app.post("/v1/contradictions/{finding_id}/review", dependencies=[Depends(require_api_key)])
def review_conflict(finding_id: str, req: ContradictionReviewRequest):
    found = review_contradiction(
        finding_id, req.decision, req.reviewer, req.review_note
    )
    if not found:
        raise HTTPException(404, "Contradiction finding not found")
    return {
        "finding_id": finding_id,
        "review_status": (
            "confirmed_conflict" if req.decision == "confirm_conflict" else "dismissed"
        ),
        "reviewer": req.reviewer,
    }


@app.post("/v1/records/{record_id}/review", dependencies=[Depends(require_api_key)])
def review(record_id: str, req: ReviewRequest):
    try:
        found = review_record(
            record_id,
            req.decision,
            req.curated_answer,
            req.source_observation_ids,
            req.reviewer,
            req.review_note,
        )
    except (ValueError, PermissionError) as exc:
        raise HTTPException(422, str(exc)) from exc
    if not found:
        raise HTTPException(404, "Record not found")
    return {
        "record_id": record_id,
        "status": "approved" if req.decision == "approve" else "rejected",
    }


@app.get("/v1/datasets/export", dependencies=[Depends(require_api_key)])
def export_dataset():
    rows = approved_dataset_rows()

    def stream():
        for row in rows:
            yield json.dumps(row, ensure_ascii=False) + "\n"

    return StreamingResponse(
        stream(),
        media_type="application/x-ndjson",
        headers={
            "Content-Disposition": "attachment; filename=cila-approved.jsonl",
            "X-CILA-Records": str(len(rows)),
        },
    )
