"""Local validation rules used by the CLI, provider, and dashboard."""

from datetime import date, datetime
from enum import StrEnum
from typing import Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator

STATES = ("Andhra Pradesh", "Telangana", "Tamil Nadu", "Kerala", "Karnataka")
DIMENSIONS = ("Culture", "Business", "Agriculture")
AS_OF = date(2026, 12, 4)
SEASON = "January 2027"
PROMPT = "regional-brief-v2"


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, str_min_length=1)


class Sentiment(StrEnum):
    POSITIVE = "POSITIVE"
    NEGATIVE = "NEGATIVE"
    MIXED = "MIXED"
    NEUTRAL = "NEUTRAL"
    UNKNOWN = "INSUFFICIENT_EVIDENCE"


class Source(Strict):
    id: str = Field(pattern=r"^E[0-9]{2,3}$")
    state: str
    dimension: Literal["Culture", "Business", "Agriculture"]
    title: str
    publisher: str
    url: str
    published: date | None
    retrieved: date
    period: Literal["Historical", "Current", "Tradition"]
    signal: Literal["Favourable", "Concern", "Context", "Non-directional"]
    topic: str
    summary: str
    limitation: str

    @field_validator("url")
    @classmethod
    def public_link(cls, value: str) -> str:
        parts = urlsplit(value)
        if parts.scheme != "https" or parts.netloc not in {
            "telanganatoday.com",
            "thesouthfirst.com",
            "www.keralatourism.org",
            "guntur.ap.gov.in",
            "starofmysore.com",
            "indianexpress.com",
            "en.wikipedia.org",
        }:
            raise ValueError("Unrecognized source host")
        return value


class Assessment(Strict):
    state: str
    dimension: Literal["Culture", "Business", "Agriculture"]
    sentiment: Sentiment
    rationale: str
    outlook: str
    opportunity: str
    risk: str
    preparation: str
    limitation: str
    refs: list[str]


class Batch(Strict):
    assessments: list[Assessment]


class Report(Batch):
    schema_version: Literal["1", "2"]
    prompt_version: Literal["regional-brief-v1", "regional-brief-v2"]
    season: Literal["January 2027"]
    as_of: date
    run_id: str = Field(pattern=r"^[0-9a-f]{32}$")
    started: datetime
    finished: datetime
    mode: Literal["LIVE_GEMINI", "OFFLINE_EXAMPLE"]
    model: str | None
    states: list[str]
    evidence_digest: str
    evidence: list[Source]
    state_summaries: dict[str, str]
    regional_outlook: str
