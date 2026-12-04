import argparse
import sys
from pathlib import Path

from pydantic import ValidationError

from pulse.analysis import generate
from pulse.contracts import STATES
from pulse.reports import publish, verify


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sankranthi Pulse | January 2027 regional intelligence"
    )
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--offline", action="store_true", help="Build a deterministic example")
    action.add_argument("--live", action="store_true", help="Request fresh Gemini analysis")
    action.add_argument("--verify", nargs="?", const="examples/season", metavar="BUNDLE")
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--all", action="store_true")
    scope.add_argument("--state", choices=STATES)
    parser.add_argument("--output", type=Path, default=Path("reports"))
    args = parser.parse_args()
    try:
        if args.verify:
            report = verify(Path(args.verify))
            print(f"Verified {report.mode}: {len(report.assessments)} assessments")
        else:
            report = generate([args.state] if args.state else STATES, args.live)
            print(
                f"{report.mode} | {len(report.assessments)} assessments | {publish(report, args.output)}"
            )
    except ValidationError:
        print("Invalid structured report or source data; no successful result.", file=sys.stderr)
        return 1
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
