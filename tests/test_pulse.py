from unittest.mock import patch

import pytest
from langchain_core.runnables import RunnableLambda
from pydantic import ValidationError

from pulse.analysis import classification, generate, sources, validate
from pulse.contracts import DIMENSIONS, STATES, Batch, Sentiment, Source
from pulse.planner import SCENARIOS, SECTORS, plan
from pulse.reports import publish, verify


@pytest.fixture
def full():
    return generate(STATES)


@pytest.mark.parametrize("state", STATES)
def test_coverage(state):
    report = generate([state])
    assert [r.dimension for r in report.assessments] == list(DIMENSIONS)
    assert {r.state for r in report.assessments} == {state}


@pytest.mark.parametrize(
    "change", ["duplicate", "omit", "cross-state", "invented", "model", "digest", "summary", "date"]
)
def test_rejects_inconsistent_report(full, change):
    rows = full.assessments
    if change == "duplicate":
        rows[-1] = rows[0]
    if change == "omit":
        rows.pop()
    if change == "cross-state":
        rows[0].refs = rows[-1].refs
    if change == "invented":
        rows[0].refs.append("E999")
    if change == "model":
        full.model = "test"
    if change == "digest":
        full.evidence_digest = "bad"
    if change == "summary":
        full.state_summaries.clear()
    if change == "date":
        full.finished = full.started.replace(year=2001)
    with pytest.raises(ValueError):
        validate(full, sources())


@pytest.mark.parametrize(
    "signs,label",
    [
        ([], Sentiment.UNKNOWN),
        (["Context"], Sentiment.UNKNOWN),
        (["Concern"], Sentiment.NEGATIVE),
        (["Favourable"], Sentiment.POSITIVE),
        (["Favourable", "Concern"], Sentiment.MIXED),
        (["Non-directional"], Sentiment.NEUTRAL),
    ],
)
def test_current_signals(signs, label):
    sample = sources()[0]
    items = [sample.model_copy(update={"period": "Current", "signal": s}) for s in signs]
    assert classification(items) == label
    assert (
        classification([sample.model_copy(update={"period": "Historical", "signal": "Favourable"})])
        == Sentiment.UNKNOWN
    )


@pytest.mark.parametrize("name", ["manifest.json", "matrix.csv", "report.json", "brief.md"])
def test_bundle_tampering(tmp_path, full, name):
    folder = publish(full, tmp_path)
    assert verify(folder) == full
    (folder / name).write_bytes(b"{}")
    with pytest.raises(ValueError):
        verify(folder)


def test_url_validation():
    row = sources()[0].model_dump()
    with pytest.raises(ValidationError):
        Source.model_validate({**row, "url": "https://127.0.0.1/local"})


@pytest.mark.parametrize("sector", SECTORS)
def test_planner_scopes_actions(sector):
    state = "Kerala"
    empty = plan(state, sector, [], sources())
    result = plan(state, sector, ["Delayed transport"], sources())
    assert empty["scenarios"] == []
    assert result["scenarios"] == [SCENARIOS["Delayed transport"]]
    assert all(s.state == state for s in result["evidence"])


def test_missing_key(monkeypatch):
    for name in ["GEMINI_API_KEY", "GOOGLE_API_KEY"]:
        monkeypatch.delenv(name, raising=False)
    with patch("pulse.provider.load_dotenv"), pytest.raises(ValueError, match="set GOOGLE_API_KEY"):
        generate(STATES, True)


@pytest.mark.parametrize("bad", [False, True])
def test_provider_chain_boundary(monkeypatch, bad):
    from pulse.provider import analyse

    monkeypatch.setenv("GOOGLE_API_KEY", "test-only")
    batch = Batch(assessments=generate(["Kerala"]).assessments)
    with patch("pulse.provider.ChatGoogleGenerativeAI") as engine:

        def respond(prompt):
            assert "State: Kerala" in prompt.to_string()
            assert '"state":"Telangana"' not in prompt.to_string()
            return {} if bad else batch

        engine.return_value.with_structured_output.return_value = RunnableLambda(respond)
        if bad:
            with pytest.raises(ValueError, match="FAILED_LIVE_ATTEMPT"):
                analyse(["Kerala"], sources())
        else:
            rows, _ = analyse(["Kerala"], sources())
            assert rows == batch.assessments
            engine.return_value.with_structured_output.assert_called_once_with(
                Batch, method="json_schema"
            )
