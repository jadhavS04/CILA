from __future__ import annotations
import secrets, logging, json
from contextlib import asynccontextmanager
from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from .settings import settings
from .storage import init_db, get_record, list_records, review_record, approved_dataset_rows, engine
from .domain import TeacherRequest, ReviewRequest, LearnResponse
from .service import execute_teacher_run
from .providers.registry import ProviderRegistry

logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))
logger = logging.getLogger("cila")

if settings.is_production and not settings.api_key:
    raise RuntimeError("CILA_API_KEY must be set in production")
@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="CILA API", version="0.1.0", lifespan=lifespan,
              docs_url=None if settings.is_production else "/docs",
              redoc_url=None if settings.is_production else "/redoc",
              openapi_url=None if settings.is_production else "/openapi.json")
if settings.cors_origins:
    app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins,
                       allow_credentials=False, allow_methods=["GET", "POST"],
                       allow_headers=["Content-Type", "X-API-Key"])


def require_api_key(x_api_key: str | None = Header(default=None)):
    if not settings.api_key:
        if settings.is_production: raise HTTPException(503, "API authentication is not configured")
        return True
    if not x_api_key or not secrets.compare_digest(x_api_key, settings.api_key):
        raise HTTPException(401, "Invalid or missing API key")
    return True

@app.get("/health/live")
def live(): return {"status": "ok"}

@app.get("/health/ready")
def ready():
    try:
        with engine.connect() as conn: conn.exec_driver_sql("SELECT 1")
        return {"status": "ready", "database": "ok"}
    except Exception as exc:
        logger.exception("Readiness check failed")
        raise HTTPException(503, "Database is not ready") from exc

@app.get("/v1/providers", dependencies=[Depends(require_api_key)])
def providers():
    return [{"name": p.name, "adapter": p.adapter, "model": p.model,
             "enabled": p.enabled, "capabilities": p.capabilities,
             "training_policy": p.training_policy.value,
             "training_eligible": p.training_eligible,
             "policy_reference": p.policy_reference} for p in ProviderRegistry().profiles]

@app.post("/v1/learn", response_model=LearnResponse, dependencies=[Depends(require_api_key)])
async def learn(req: TeacherRequest):
    try:
        run_id, record_id, outputs = await execute_teacher_run(req.question, req.providers)
    except ValueError as exc: raise HTTPException(400, str(exc)) from exc
    return LearnResponse(run_id=run_id, record_id=record_id, status="pending_review", outputs=outputs)

@app.get("/v1/records", dependencies=[Depends(require_api_key)])
def records(): return list_records()

@app.get("/v1/records/{record_id}", dependencies=[Depends(require_api_key)])
def record_detail(record_id: str):
    result = get_record(record_id)
    if not result: raise HTTPException(404, "Record not found")
    record, run, observations = result
    return {"id": record.id, "status": record.status, "question": run.question,
            "curated_answer": record.curated_answer,
            "source_observation_ids": json.loads(record.source_observation_ids),
            "observations": [{"id": o.id, "provider": o.provider, "model": o.model,
              "text": o.text, "error_type": o.error_type, "policy": o.policy,
              "training_eligible": o.training_eligible, "latency_ms": o.latency_ms} for o in observations]}

@app.post("/v1/records/{record_id}/review", dependencies=[Depends(require_api_key)])
def review(record_id: str, req: ReviewRequest):
    try:
        found = review_record(record_id, req.decision, req.curated_answer,
                              req.source_observation_ids, req.reviewer, req.review_note)
    except (ValueError, PermissionError) as exc:
        raise HTTPException(422, str(exc)) from exc
    if not found: raise HTTPException(404, "Record not found")
    return {"record_id": record_id, "status": "approved" if req.decision == "approve" else "rejected"}

@app.get("/v1/datasets/export", dependencies=[Depends(require_api_key)])
def export_dataset():
    rows = approved_dataset_rows()
    def stream():
        for row in rows: yield json.dumps(row, ensure_ascii=False) + "\n"
    return StreamingResponse(stream(), media_type="application/x-ndjson",
                             headers={"Content-Disposition": "attachment; filename=cila-approved.jsonl",
                                      "X-CILA-Records": str(len(rows))})
