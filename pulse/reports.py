"""Publish complete bundles by a directory rename; verify without following manifest paths."""

import csv
import hashlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .analysis import sources, validate
from .contracts import Report


def render(report: Report) -> dict[str, bytes]:
    records = {s.id: s for s in sources()}
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(
        ["state", "dimension", "sentiment", "interpretation", "outlook", "preparation", "evidence"]
    )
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
    validate(report, sources())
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
    validate(report, sources())
    if hashes(files) != json.loads((folder / names[-1]).read_bytes()) or files != render(report):
        raise ValueError("Bundle content or manifest mismatch")
    return report
