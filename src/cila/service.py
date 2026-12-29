from __future__ import annotations
import asyncio, time, uuid
from .domain import ProviderOutput, TrainingPolicy
from .providers import GenerationRequest, ProviderRegistry
from .storage import Run, Observation, KnowledgeRecord, add_run
from .policy import assess_training_use
from .settings import settings

async def execute_teacher_run(question: str, provider_names: list[str] | None = None):
    registry = ProviderRegistry()
    profiles = registry.enabled()
    if provider_names:
        profiles = [p for p in profiles if p.name in set(provider_names)]
    if not profiles:
        raise ValueError("No enabled teachers selected. Configure providers.yaml first.")
    if len(profiles) > settings.max_concurrent_teachers:
        raise ValueError("Selected teacher count exceeds CILA_MAX_CONCURRENT_TEACHERS")
    run_id, record_id = str(uuid.uuid4()), str(uuid.uuid4())
    semaphore = asyncio.Semaphore(settings.max_concurrent_teachers)

    async def call(profile):
        decision = assess_training_use(profile)
        # review_required/deny providers are not queried: no content is collected before review.
        if profile.training_policy in {TrainingPolicy.REVIEW_REQUIRED, TrainingPolicy.DENY}:
            return profile, None, 0, f"Provider blocked by policy state: {profile.training_policy.value}", decision
        start = time.perf_counter()
        try:
            async with semaphore:
                provider = registry.create(profile)
                result = await provider.generate(GenerationRequest(prompt=question))
            return profile, result.text, int((time.perf_counter()-start)*1000), None, decision
        except Exception as exc:
            return profile, None, int((time.perf_counter()-start)*1000), type(exc).__name__, decision

    results = await asyncio.gather(*(call(p) for p in profiles))
    observations, outputs = [], []
    for profile, text, latency, error, decision in results:
        oid = str(uuid.uuid4())
        observations.append(Observation(id=oid, run_id=run_id, provider=profile.name,
            model=profile.model, text=text, error_type=error, policy=profile.training_policy.value,
            training_eligible=decision.allowed and text is not None,
            policy_reference=profile.policy_reference, policy_reviewed_at=profile.policy_reviewed_at,
            latency_ms=latency))
        outputs.append(ProviderOutput(provider=profile.name, model=profile.model, text=text,
            error=error, policy=profile.training_policy, training_eligible=decision.allowed and text is not None,
            latency_ms=latency, capabilities=profile.capabilities))
    run = Run(id=run_id, question=question)
    record = KnowledgeRecord(id=record_id, run_id=run_id)
    add_run(run, observations, record)
    return run_id, record_id, outputs
