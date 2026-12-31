"""Policy-aware semantic grouping and contradiction candidate detection."""
from __future__ import annotations

import re
import unicodedata
import uuid
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from math import sqrt
from typing import Any, Protocol

TOKEN_RE = re.compile(r"[a-z0-9]+(?:['’][a-z]+)?", re.IGNORECASE)
NUMBER_RE = re.compile(r"(?<![a-z])[-+]?\d+(?:\.\d+)?%?")
URL_RE = re.compile(r"""https?://[^\s<>"')\]]+""", re.IGNORECASE)
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n+")
STOP_WORDS = frozenset(
    "a an the and or but if then than of in on at to for from by with as is are was "
    "were be been being it its this that these those we they them their he she you "
    "your i my our us have has had do does did can could should would will may might "
    "must about into over under after before during there here also very more most "
    "some any each both such only around".split()
)
NEGATION = frozenset({
    "no", "not", "never", "cannot", "can't", "dont", "doesnt", "isnt", "arent",
    "wasnt", "werent", "without", "neither", "none", "false", "fail", "fails",
})
OPPOSITES = {
    "increase": ("direction", "up"), "increases": ("direction", "up"),
    "increased": ("direction", "up"), "rising": ("direction", "up"),
    "rise": ("direction", "up"), "higher": ("level", "up"), "high": ("level", "up"),
    "decrease": ("direction", "down"), "decreases": ("direction", "down"),
    "decreased": ("direction", "down"), "fall": ("direction", "down"),
    "falls": ("direction", "down"), "falling": ("direction", "down"),
    "lower": ("level", "down"), "low": ("level", "down"),
    "enable": ("availability", "on"), "enabled": ("availability", "on"),
    "disable": ("availability", "off"), "disabled": ("availability", "off"),
    "present": ("presence", "yes"), "absent": ("presence", "no"),
    "safe": ("safety", "yes"), "unsafe": ("safety", "no"),
    "effective": ("effectiveness", "yes"), "ineffective": ("effectiveness", "no"),
    "before": ("sequence", "before"), "after": ("sequence", "after"),
    "positive": ("polarity", "positive"), "negative": ("polarity", "negative"),
    "open": ("state", "open"), "closed": ("state", "closed"),
    "true": ("truth", "true"), "false": ("truth", "false"),
}
CANONICAL = {
    "orbits": "orbit", "orbiting": "orbit", "revolves": "orbit",
    "revolving": "orbit", "circles": "orbit", "boils": "boil",
    "boiling": "boil", "boiled": "boil", "cities": "city",
    "studies": "study", "children": "child", "people": "person",
}
PROMPT_LABELS = ("answer:", "response:", "final answer:", "assistant:")


class EmbeddingEncoder(Protocol):
    def encode(self, texts: list[str]) -> Any: ...


@dataclass(frozen=True)
class ClaimCandidate:
    id: str
    observation_id: str
    provider: str
    text: str
    normalized_text: str
    polarity: int
    numbers: tuple[str, ...]
    opposition_signals: tuple[tuple[str, str], ...]
    features: tuple[str, ...]


@dataclass(frozen=True)
class ClaimCluster:
    id: str
    canonical_text: str
    normalized_text: str
    claim_ids: tuple[str, ...]
    source_observation_ids: tuple[str, ...]
    providers: tuple[str, ...]
    cohesion: float


@dataclass(frozen=True)
class ContradictionCandidate:
    id: str
    left_claim_id: str
    right_claim_id: str
    finding_type: str
    similarity: float
    detail: str


@dataclass(frozen=True)
class KnowledgeAnalysis:
    claims: tuple[ClaimCandidate, ...] = ()
    clusters: tuple[ClaimCluster, ...] = ()
    contradictions: tuple[ContradictionCandidate, ...] = ()
    backend: str = "tfidf-cosine"
    similarity_threshold: float = 0.56


def _clean_sentence(sentence: str) -> str:
    sentence = unicodedata.normalize("NFKC", sentence)
    sentence = re.sub(r"^\s*(?:[-*•]+|\d+[.)])\s*", "", sentence)
    sentence = re.sub(r"^\s*#+\s*", "", sentence)
    sentence = sentence.strip()
    sentence = re.sub(r"""^[\"'*_]+|[\"'*_]+$""", "", sentence)
    sentence = re.sub(r"\s+", " ", sentence)
    return sentence.rstrip(".,;:!?")


def split_claims(text: str | None) -> list[str]:
    """Split a provider response into sentence-sized candidate claims."""
    if not text:
        return []
    without_urls = URL_RE.sub(" ", text)
    candidates: list[str] = []
    for raw in SENTENCE_SPLIT_RE.split(without_urls):
        sentence = _clean_sentence(raw)
        if not sentence:
            continue
        if sentence.lower().startswith(PROMPT_LABELS):
            sentence = sentence.split(":", 1)[-1].strip()
        if len(TOKEN_RE.findall(sentence)) < 3:
            continue
        if sentence not in candidates:
            candidates.append(sentence)
    return candidates


def _stem_token(token: str) -> str:
    token = token.replace("’", "'").lower()
    if token in CANONICAL:
        return CANONICAL[token]
    if len(token) > 5 and token.endswith("ies"):
        return token[:-3] + "y"
    if len(token) > 5 and token.endswith("ing"):
        return token[:-3]
    if len(token) > 4 and token.endswith("ed"):
        return token[:-2]
    if len(token) > 4 and token.endswith("s") and not token.endswith("ss"):
        return token[:-1]
    return token


def _claim_features(text: str):
    tokens = [_stem_token(token) for token in TOKEN_RE.findall(text)]
    negations = sum(1 for token in tokens if token in NEGATION)
    polarity = -1 if negations % 2 else 1
    numbers = tuple(sorted(set(NUMBER_RE.findall(text))))
    signals = tuple(sorted({
        pair for token in tokens if (pair := OPPOSITES.get(token)) is not None
    }))
    features: list[str] = []
    for token in tokens:
        if token in STOP_WORDS or token in NEGATION or token.isdigit():
            continue
        if NUMBER_RE.fullmatch(token):
            continue
        opposite = OPPOSITES.get(token)
        if opposite:
            features.append(f"opposite:{opposite[0]}")
        elif len(token) > 2:
            features.append(token)
    return tuple(features), polarity, numbers, signals


def _normalize(text: str) -> str:
    return " ".join(_claim_features(text)[0])


def _cosine(left: Counter[str], right: Counter[str], idf: dict[str, float]) -> float:
    if not left or not right:
        return 0.0
    a = {token: count * idf.get(token, 1.0) for token, count in left.items()}
    b = {token: count * idf.get(token, 1.0) for token, count in right.items()}
    dot = sum(value * b.get(token, 0.0) for token, value in a.items())
    norm_a = sqrt(sum(value * value for value in a.values()))
    norm_b = sqrt(sum(value * value for value in b.values()))
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0


@lru_cache(maxsize=2)
def _build_encoder() -> EmbeddingEncoder | None:
    from os import getenv

    model_id = getenv("CILA_EMBEDDING_MODEL", "").strip()
    if not model_id:
        return None
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        return None
    return SentenceTransformer(model_id)


def _dense_similarities(texts: list[str], encoder: EmbeddingEncoder) -> list[list[float]]:
    vectors = encoder.encode(texts)
    rows = []
    for vector in vectors:
        norm = sqrt(sum(float(value) * float(value) for value in vector))
        rows.append([float(value) / norm if norm else 0.0 for value in vector])
    return [[sum(a * b for a, b in zip(left, right, strict=True)) for right in rows] for left in rows]


def _contradiction_type(left: ClaimCandidate, right: ClaimCandidate) -> str | None:
    if left.polarity != right.polarity:
        return "polarity"
    left_signals, right_signals = dict(left.opposition_signals), dict(right.opposition_signals)
    if any(
        family in right_signals and right_signals[family] != value
        for family, value in left_signals.items()
    ):
        return "opposing_direction"
    if left.numbers and right.numbers and set(left.numbers) != set(right.numbers):
        return "conflicting_values"
    return None


def analyze_observations(
    observations: list[Any],
    *,
    similarity_threshold: float = 0.56,
    encoder: EmbeddingEncoder | None = None,
) -> KnowledgeAnalysis:
    """Group claims and flag possibly inconsistent statements for human review."""
    if not 0.1 <= similarity_threshold <= 1:
        raise ValueError("similarity_threshold must be between 0.1 and 1.0")

    claims: list[ClaimCandidate] = []
    for observation in observations:
        if not observation.text:
            continue
        observation_id = str(observation.id)
        provider = str(observation.provider or "unknown")
        seen: set[str] = set()
        for sentence in split_claims(observation.text):
            normalized = _normalize(sentence)
            if not normalized or normalized in seen:
                continue
            seen.add(normalized)
            features, polarity, numbers, signals = _claim_features(sentence)
            claims.append(ClaimCandidate(
                id=str(uuid.uuid4()),
                observation_id=observation_id,
                provider=provider,
                text=sentence,
                normalized_text=normalized,
                polarity=polarity,
                numbers=numbers,
                opposition_signals=signals,
                features=features,
            ))

    if not claims:
        return KnowledgeAnalysis(similarity_threshold=similarity_threshold)

    active_encoder = encoder
    if active_encoder is None:
        try:
            active_encoder = _build_encoder()
        except Exception:
            active_encoder = None

    if active_encoder is not None:
        try:
            similarities = _dense_similarities([claim.text for claim in claims], active_encoder)
            backend = "sentence-transformers"
        except Exception:
            active_encoder = None
            similarities = []
            backend = "tfidf-cosine"
    else:
        similarities = []
        backend = "tfidf-cosine"

    if active_encoder is None:
        counters = [Counter(claim.features) for claim in claims]
        document_frequency: Counter[str] = Counter()
        for counter in counters:
            document_frequency.update(counter.keys())
        total = max(1, len(counters))
        idf = {
            token: 1.0 + (total / (1 + frequency)) ** 0.25
            for token, frequency in document_frequency.items()
        }
        similarities = [[_cosine(left, right, idf) for right in counters] for left in counters]

    parent = list(range(len(claims)))

    def find(index: int) -> int:
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    def union(left: int, right: int) -> None:
        root_left, root_right = find(left), find(right)
        if root_left != root_right:
            parent[root_right] = root_left

    for i in range(len(claims)):
        for j in range(i + 1, len(claims)):
            if similarities[i][j] >= similarity_threshold:
                union(i, j)

    grouped: dict[int, list[int]] = {}
    for index in range(len(claims)):
        grouped.setdefault(find(index), []).append(index)

    clusters: list[ClaimCluster] = []
    for members in grouped.values():
        # Select a source sentence as the representative; do not invent a summary.
        medoid = max(
            members,
            key=lambda index: (
                sum(similarities[index][other] for other in members if index != other),
                len(claims[index].text),
            ),
        )
        pair_scores = [
            similarities[left][right]
            for left in members for right in members if left < right
        ]
        cohesion = sum(pair_scores) / len(pair_scores) if pair_scores else 1.0
        clusters.append(ClaimCluster(
            id=str(uuid.uuid4()),
            canonical_text=claims[medoid].text,
            normalized_text=claims[medoid].normalized_text,
            claim_ids=tuple(claims[index].id for index in members),
            source_observation_ids=tuple(
                sorted({claims[index].observation_id for index in members})
            ),
            providers=tuple(sorted({claims[index].provider for index in members})),
            cohesion=round(cohesion, 4),
        ))

    descriptions = {
        "polarity": "Statements share a topic but express opposite polarity.",
        "opposing_direction": "Statements use opposing direction or state terms.",
        "conflicting_values": "Statements assign different numeric values to a similar claim.",
    }
    contradictions: list[ContradictionCandidate] = []
    for i in range(len(claims)):
        for j in range(i + 1, len(claims)):
            similarity = similarities[i][j]
            if similarity < similarity_threshold:
                continue
            kind = _contradiction_type(claims[i], claims[j])
            if kind is None:
                continue
            detail = (
                f"{descriptions[kind]} This is a heuristic conflict candidate, "
                "not a determination of which statement is correct."
            )
            contradictions.append(ContradictionCandidate(
                id=str(uuid.uuid4()),
                left_claim_id=claims[i].id,
                right_claim_id=claims[j].id,
                finding_type=kind,
                similarity=round(similarity, 4),
                detail=detail,
            ))

    return KnowledgeAnalysis(
        claims=tuple(claims),
        clusters=tuple(clusters),
        contradictions=tuple(contradictions),
        backend=backend,
        similarity_threshold=similarity_threshold,
    )


def extract_source_urls(text: str | None) -> list[str]:
    """Return unique HTTP(S) references from an observation; no URL is trusted."""
    if not text:
        return []
    output: list[str] = []
    for raw_url in URL_RE.findall(text):
        url = raw_url.rstrip(".,;:!?")
        if url not in output:
            output.append(url)
    return output
