"""Publish complete bundles by a directory rename; verify without following manifest paths."""

import csv
import hashlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .analysis import sources, validate
from .contracts import Assessment, Report


def temporal_notes(report: Report, row: Assessment) -> tuple[list[str], list[str]]:
    current: list[str] = []
    context: list[str] = []
    for source in report.evidence:
        if source.id in row.refs:
            line = (
                f"{source.id} · {source.published or 'undated'} · {source.period}: {source.summary}"
            )
            (current if source.period == "Current" else context).append(line)
    return current, context


def render(report: Report) -> dict[str, bytes]:
    records = {s.id: s for s in report.evidence}
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n")
    header = [
        "state",
        "dimension",
        "sentiment",
        "interpretation",
        "outlook",
        "preparation",
        "evidence",
    ]
    if report.schema_version == "2":
        header.extend(["current_observations", "historical_context"])
    writer.writerow(header)
    md = [
        f"# Sankranthi Pulse | {report.season}",
        f"{report.mode} · As of {report.as_of}",
        report.regional_outlook,
    ]
    for r in report.assessments:
        values = [
            r.state,
            r.dimension,
            r.sentiment,
            r.rationale,
            r.outlook,
            r.preparation,
            ", ".join(r.refs),
        ]
        current, past = temporal_notes(report, r)
        if report.schema_version == "2":
            values.extend([" | ".join(current), " | ".join(past)])
        writer.writerow(
            ["'" + v if v.lstrip().startswith(("=", "+", "-", "@")) else v for v in values]
        )
        md.extend(
            [
                f"## {r.state} · {r.dimension}",
                f"**{r.sentiment}** — {r.rationale}",
                f"Outlook: {r.outlook}",
                f"Opportunity: {r.opportunity}",
                f"Risk: {r.risk}",
                f"Preparation: {r.preparation}",
                f"Limitations: {r.limitation}",
            ]
        )
        if report.schema_version == "2":
            md.extend(
                [
                    "**Dated current evidence**",
                    *(current or ["None in snapshot."]),
                    "**Historical and cultural context**",
                    *(past or ["None in snapshot."]),
                ]
            )
        for ref in r.refs:
            s = records[ref]
            md.append(
                f"- [{ref} · {s.title}]({s.url}) ({s.period}, {s.published or 'undated'}): {s.summary}"
            )
    return {
        "report.json": report.model_dump_json(indent=2).encode(),
        "brief.md": "\n\n".join(md).encode(),
        "matrix.csv": buf.getvalue().encode(),
    }


def hashes(files: dict[str, bytes]) -> dict[str, str]:
    return {n: hashlib.sha256(b).hexdigest() for n, b in files.items()}


def publish(report: Report, parent: Path) -> Path:
    validate(report, sources(report.schema_version))
    parent.mkdir(parents=True, exist_ok=True)
    target = parent / report.run_id
    files = render(report)
    with TemporaryDirectory(dir=parent) as temp:
        staging = Path(temp) / "bundle"
        staging.mkdir()
        for name, data in files.items():
            (staging / name).write_bytes(data)
        (staging / "manifest.json").write_text(
            json.dumps(hashes(files), indent=2), encoding="utf8", newline="\n"
        )
        staging.rename(target)
    return target


def verify(folder: Path) -> Report:
    names = ("report.json", "brief.md", "matrix.csv", "manifest.json")
    if any(
        (folder / n).is_symlink()
        or not (folder / n).is_file()
        or (folder / n).stat().st_size > 4000000
        for n in names
    ):
        raise ValueError("Missing or unsafe report artifact")
    files = {n: (folder / n).read_bytes() for n in names[:-1]}
    report = Report.model_validate_json(files["report.json"])
    validate(report, sources(report.schema_version))
    if hashes(files) != json.loads((folder / names[-1]).read_bytes()) or files != render(report):
        raise ValueError("Bundle content or manifest mismatch")
    return report
