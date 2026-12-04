import csv
import io
import json
from http import HTTPStatus
from unittest.mock import patch

import httpx
import pytest
from google.genai.errors import ClientError
from langchain_core.exceptions import OutputParserException
from langchain_core.runnables import RunnableLambda

from pulse.analysis import generate, sources
from pulse.contracts import STATES, Batch
from pulse.diagnostics import LiveFailure, diagnose
from pulse.provider import check_state
from pulse.reports import render, verify


def test_transient_retry_checkpoint_and_resume(tmp_path, monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "test-only")
    called = []

    def reply(prompt):
        state = prompt.messages[-1].content.splitlines()[0].removeprefix("State: ")
        called.append(state)
        if state == "Telangana" and called.count(state) <= 2:
            raise httpx.ReadTimeout("private-test-marker")
        return Batch(assessments=generate([state]).assessments)

    with (
        patch("pulse.provider.load_dotenv"),
        patch("pulse.provider.ChatGoogleGenerativeAI") as engine,
        patch("pulse.provider.time.sleep") as pause,
    ):
        engine.return_value.with_structured_output.return_value = RunnableLambda(reply)
        with pytest.raises(LiveFailure, match="Telangana / TIMEOUT") as failure:
            generate(STATES, True, tmp_path)
        assert "private-test-marker" not in str(failure.value)
        assert engine.call_args.kwargs["max_retries"] == 1
        pause.assert_called_once()
        assert [verify(p).states for p in tmp_path.iterdir() if p.is_dir()] == [["Andhra Pradesh"]]
        progress = json.loads((tmp_path / "progress.json").read_bytes())
        assert (progress["status"], progress["state"], progress["validated_states"]) == (
            "FAILED_LIVE_ATTEMPT",
            "Telangana",
            ["Andhra Pradesh"],
        )
        report = generate(STATES, True, tmp_path)
        assert len(report.assessments) == 15 and called.count("Andhra Pradesh") == 1
        monkeypatch.setenv("GEMINI_MODEL", "different-model")
        with pytest.raises(ValueError, match="Incompatible checkpoint"):
            generate(STATES, True, tmp_path)


@pytest.mark.parametrize(
    "code,category",
    [
        (HTTPStatus.UNAUTHORIZED.value, "AUTHENTICATION"),
        (HTTPStatus.NOT_FOUND.value, "MODEL_UNAVAILABLE"),
        (HTTPStatus.TOO_MANY_REQUESTS.value, "RATE_LIMIT"),
    ],
)
def test_wrapped_provider_error(code, category):
    root = ClientError(
        code, {"error": {"message": "private-test-marker", "status": "provider status"}}
    )
    wrapper = RuntimeError("private-test-marker")
    wrapper.__cause__ = root
    failure = diagnose("Kerala", wrapper)
    assert failure.category == category and failure.state == "Kerala"
    assert "private-test-marker" not in str(failure)


def test_parser_and_transport_categories():
    assert (
        diagnose("Kerala", OutputParserException("sensitive response")).category
        == "STRUCTURED_PARSE"
    )
    assert diagnose("Kerala", httpx.ConnectError("sensitive endpoint")).category == "CONNECTION"


def test_daily_limit_does_not_trigger_an_immediate_retry():
    error = ClientError(
        HTTPStatus.TOO_MANY_REQUESTS.value,
        {
            "error": {
                "details": [{"violations": [{"quotaId": "RequestsPerDay"}]}, {"retryDelay": "3s"}]
            }
        },
    )
    failure = diagnose("Tamil Nadu", error)
    assert failure.retry_after is None and "Daily quota" in str(failure)


@pytest.mark.parametrize(
    "change,category",
    [
        ("state", "STATE_MISMATCH"),
        ("missing", "DIMENSION_COVERAGE"),
        ("reference", "EVIDENCE_REFERENCES"),
        ("label", "SENTIMENT_MISMATCH"),
    ],
)
def test_immediate_semantic_diagnostics(change, category):
    batch = Batch(assessments=generate(["Kerala"]).assessments)
    if change == "state":
        batch.assessments[0].state = "Karnataka"
    if change == "missing":
        batch.assessments.pop()
    if change == "reference":
        batch.assessments[0].refs.append("E999")
    if change == "label":
        batch.assessments[0].sentiment = batch.assessments[1].sentiment
    with pytest.raises(LiveFailure) as failure:
        check_state("Kerala", batch, sources())
    assert failure.value.category == category


def test_time_lenses_in_exports():
    report = generate(["Telangana"])
    rows = list(csv.DictReader(io.StringIO(render(report)["matrix.csv"].decode())))
    crop = next(row for row in rows if row["dimension"] == "Agriculture")
    assert "2026-11-29" in crop["current_observations"]
    assert "2025-05-10" in crop["historical_context"]
    assert crop["outlook"].startswith("If ")
