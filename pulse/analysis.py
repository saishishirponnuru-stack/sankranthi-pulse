import hashlib
from collections.abc import Sequence
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from pydantic import TypeAdapter

from .contracts import AS_OF, DIMENSIONS, STATES, Assessment, Report, Sentiment, Source
from .preparation import BRIEFS

REGISTRY = Path(__file__).resolve().parents[1] / "data" / "evidence.json"


def sources(version: str = "2") -> list[Source]:
    records = TypeAdapter(list[Source]).validate_json(
        (REGISTRY.with_name("evidence-v1.json") if version == "1" else REGISTRY).read_bytes()
    )
    if len({s.id for s in records}) != len(records) or any(
        s.state not in STATES
        or s.retrieved > AS_OF
        or (s.published and s.published > s.retrieved)
        or (s.period == "Current" and not s.published)
        for s in records
    ):
        raise ValueError("Invalid evidence registry dates, states or identifiers")
    return records


def digest(records: list[Source]) -> str:
    return hashlib.sha256(TypeAdapter(list[Source]).dump_json(records)).hexdigest()


def relevant(records: list[Source], state: str, dim: str) -> list[Source]:
    return [s for s in records if s.state == state and s.dimension == dim]


def classification(records: list[Source]) -> Sentiment:
    signs = {s.signal for s in records if s.period == "Current"}
    if {"Concern", "Favourable"} <= signs:
        return Sentiment.MIXED
    if "Concern" in signs:
        return Sentiment.NEGATIVE
    if "Favourable" in signs:
        return Sentiment.POSITIVE
    if "Non-directional" in signs:
        return Sentiment.NEUTRAL
    return Sentiment.UNKNOWN


def offline(state: str, dim, records: list[Source]) -> Assessment:
    current = [s.summary for s in records if s.period == "Current"]
    brief = BRIEFS[state, dim]
    rationale = " ".join(current)
    if not rationale:
        rationale = "No current directional observation."
    elif classification(records) == Sentiment.UNKNOWN:
        rationale += " Arrangements alone do not establish sentiment."
    action = {
        "Culture": "Confirm dates and arrangements with local organisers.",
        "Business": "Check reservations and supplier lead times before adding capacity.",
        "Agriculture": "Confirm district arrivals, procurement terms and weather advisories before dispatch.",
    }[dim]
    return Assessment(
        state=state,
        dimension=dim,
        sentiment=classification(records),
        rationale=rationale,
        outlook=brief.outlook,
        opportunity=brief.opportunity,
        risk=brief.risk,
        preparation=action,
        limitation="; ".join(dict.fromkeys(s.limitation for s in records))
        or "No matching evidence.",
        refs=[s.id for s in records],
    )


def summaries(rows: list[Assessment], states: Sequence[str]) -> dict[str, str]:
    return {
        state: " ".join(f"{r.dimension}: {r.rationale}" for r in rows if r.state == state)
        for state in states
    }


def regional(rows: list[Assessment]) -> str:
    missing = sum(r.sentiment == Sentiment.UNKNOWN for r in rows)
    return (
        f"Current direction is unresolved for {missing} of {len(rows)} assessments. "
        "Compare local signals separately: a documented pilgrimage arrangement is not a retail sales forecast, "
        "and a district procurement concern does not establish a statewide harvest outcome."
    )


def validate(report: Report, records: list[Source]) -> None:
    states = report.states
    if (
        not states
        or not set(states) <= set(STATES)
        or len(states) != len(set(states))
        or len(states) not in (1, 5)
    ):
        raise ValueError("Invalid declared state scope")
    expected = {(s, d) for s in states for d in DIMENSIONS}
    if {(r.state, r.dimension) for r in report.assessments} != expected or len(
        report.assessments
    ) != len(expected):
        raise ValueError("Duplicate, missing or invalid assessment")
    for r in report.assessments:
        items = relevant(records, r.state, r.dimension)
        if set(r.refs) != {s.id for s in items} or len(r.refs) != len(set(r.refs)):
            raise ValueError("Evidence references do not match assessment scope")
        if r.sentiment != classification(items):
            raise ValueError("Classification inconsistent with dated evidence signals")
    if (
        report.prompt_version != "regional-brief-v" + report.schema_version
        or report.evidence != [s for s in records if s.state in states]
        or report.evidence_digest != digest(records)
        or report.as_of != AS_OF
        or report.finished < report.started
        or bool(report.model) != (report.mode == "LIVE_GEMINI")
        or report.state_summaries != summaries(report.assessments, states)
        or report.regional_outlook != regional(report.assessments)
    ):
        raise ValueError("Inconsistent report metadata or synthesis")


def generate(states: Sequence[str], live: bool = False, checkpoints: Path | None = None) -> Report:
    started = datetime.now(timezone.utc)
    records = sources()
    model = None
    if live:
        from .provider import analyse

        rows, model = analyse(states, records, checkpoints)
    else:
        rows = [offline(s, d, relevant(records, s, d)) for s in states for d in DIMENSIONS]
    return assemble(states, rows, model, started, records)


def assemble(
    states: Sequence[str],
    rows: list[Assessment],
    model: str | None,
    started: datetime,
    records: list[Source],
) -> Report:
    report = Report(
        schema_version="2",
        prompt_version="regional-brief-v2",
        season="January 2027",
        as_of=AS_OF,
        run_id=uuid4().hex,
        started=started,
        finished=datetime.now(timezone.utc),
        mode="LIVE_GEMINI" if model else "OFFLINE_EXAMPLE",
        model=model,
        states=list(states),
        evidence_digest=digest(records),
        evidence=[s for s in records if s.state in states],
        assessments=rows,
        state_summaries=summaries(rows, states),
        regional_outlook=regional(rows),
    )
    validate(report, records)
    return report
