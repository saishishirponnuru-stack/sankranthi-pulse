import argparse
import sys
from pathlib import Path
from tempfile import mkdtemp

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
    parser.add_argument(
        "--resume",
        type=Path,
        metavar="CHECKPOINT_DIR",
        help="Reuse validated live state bundles from this run",
    )
    args = parser.parse_args()
    if args.resume and not args.live:
        parser.error("--resume requires --live")
    try:
        if args.verify:
            report = verify(Path(args.verify))
            print(f"Verified {report.mode}: {len(report.assessments)} assessments")
        else:
            checkpoints = None
            if args.live:
                if args.resume and not args.resume.is_dir():
                    parser.error("Checkpoint directory not found")
                args.output.mkdir(parents=True, exist_ok=True)
                checkpoints = args.resume or Path(mkdtemp(prefix="state-work-", dir=args.output))
                print(f"State checkpoints (not a completed suite): {checkpoints}", flush=True)
            report = generate([args.state] if args.state else STATES, args.live, checkpoints)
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
