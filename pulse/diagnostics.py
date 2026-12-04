"""Translate provider errors using typed causes, never exception messages."""

import re
from http import HTTPStatus

import httpx
from google.genai.errors import APIError
from langchain_core.exceptions import OutputParserException
from pydantic import ValidationError


class LiveFailure(ValueError):
    def __init__(self, state: str, category: str, advice: str, retry_after: float | None = None):
        self.state = state
        self.category = category
        self.retry_after = retry_after
        super().__init__(f"FAILED_LIVE_ATTEMPT [{state} / {category}]: {advice}")


def diagnose(state: str, error: Exception) -> LiveFailure:
    causes: list[BaseException] = []
    cursor: BaseException | None = error
    while cursor is not None and cursor not in causes:
        causes.append(cursor)
        cursor = cursor.__cause__ or cursor.__context__
    api = next((e for e in causes if isinstance(e, APIError)), None)
    if api:
        code = api.code
        payload = api.details if isinstance(api.details, dict) else {}
        body = payload.get("error", payload)
        details = body.get("details") if isinstance(body, dict) else None
        items = (
            [item for item in details if isinstance(item, dict)]
            if isinstance(details, list)
            else []
        )
        if any(item.get("reason") == "API_KEY_INVALID" for item in items):
            return LiveFailure(state, "AUTHENTICATION", "Google rejected the configured API key.")
        if code == HTTPStatus.TOO_MANY_REQUESTS.value:
            delay = 60.0
            daily = False
            for item in items:
                hint = str(item.get("retryDelay", ""))
                if re.fullmatch(r"[0-9]{1,6}(?:\.[0-9]+)?s", hint):
                    delay = float(hint[:-1])
                for violation in item.get("violations", []):
                    if isinstance(violation, dict):
                        daily |= "day" in str(violation.get("quotaId", "")).lower()
            return LiveFailure(
                state,
                "RATE_LIMIT",
                f"Google returned HTTP {HTTPStatus.TOO_MANY_REQUESTS.value}. "
                + (
                    "Daily quota indicated; resume after quota renewal."
                    if daily
                    else f"Resume after the rate window (backoff: {delay:g} seconds)."
                ),
                None if daily else delay,
            )
        if code in (HTTPStatus.UNAUTHORIZED.value, HTTPStatus.FORBIDDEN.value):
            return LiveFailure(state, "AUTHENTICATION", "Check API key and model permissions.")
        if code == HTTPStatus.NOT_FOUND.value:
            return LiveFailure(
                state, "MODEL_UNAVAILABLE", "Check GEMINI_MODEL against your enabled models."
            )
        if code in (HTTPStatus.REQUEST_TIMEOUT.value, HTTPStatus.GATEWAY_TIMEOUT.value):
            return LiveFailure(state, "TIMEOUT", "Provider request timed out.", 3)
        if code in (
            HTTPStatus.INTERNAL_SERVER_ERROR.value,
            HTTPStatus.BAD_GATEWAY.value,
            HTTPStatus.SERVICE_UNAVAILABLE.value,
        ):
            return LiveFailure(
                state, "TEMPORARY_SERVICE", "Google service is temporarily unavailable.", 3
            )
        return LiveFailure(
            state,
            "PROVIDER_REQUEST",
            f"Provider rejected request (HTTP {code}); check key restrictions and configuration.",
        )
    for cause in causes:
        if isinstance(cause, ValidationError):
            return LiveFailure(
                state,
                "SCHEMA_VALIDATION",
                "Structured fields did not match the regional assessment schema.",
            )
        if isinstance(cause, OutputParserException):
            return LiveFailure(
                state, "STRUCTURED_PARSE", "The model did not return a parseable structured answer."
            )
        if isinstance(cause, (TimeoutError, httpx.TimeoutException)):
            return LiveFailure(state, "TIMEOUT", "Check connectivity and try again.", 3)
        if isinstance(cause, (ConnectionError, httpx.TransportError)):
            return LiveFailure(state, "CONNECTION", "Connection to Google failed.", 3)
    return LiveFailure(
        state,
        "PROVIDER_FAILURE",
        "Provider call failed before valid structured output was available.",
    )
