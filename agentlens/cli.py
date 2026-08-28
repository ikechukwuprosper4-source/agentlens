"""Command-line interface for AgentLens."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from . import __version__
from .evaluate import evaluate
from .models import read_events
from .redact import redact_text


def _load(path: str):
    with Path(path).open(encoding="utf-8") as handle:
        return read_events(handle)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agentlens",
        description="Local-first observability for AI-agent runs",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    show = sub.add_parser("show", help="summarize a JSONL trace")
    show.add_argument("trace")

    check = sub.add_parser("evaluate", help="evaluate a trace against JSON rules")
    check.add_argument("trace")
    check.add_argument("rules")

    validate = sub.add_parser("validate", help="validate a JSONL trace")
    validate.add_argument("trace")

    redact = sub.add_parser("redact", help="redact common secrets from a text file")
    redact.add_argument("input")
    redact.add_argument("output")

    args = parser.parse_args(argv)
    if args.command == "show":
        events = _load(args.trace)
        print(json.dumps({
            "run_id": events[0].run_id if events else None,
            "events": len(events),
            "event_types": sorted({e.event for e in events}),
        }, indent=2))
        return 0
    if args.command == "evaluate":
        events = _load(args.trace)
        rules = json.loads(Path(args.rules).read_text(encoding="utf-8"))
        report = evaluate(events, rules)
        print(json.dumps(report, indent=2))
        return 0 if report["passed"] else 1
    if args.command == "validate":
        events = _load(args.trace)
        run_ids = sorted({event.run_id for event in events})
        print(json.dumps({"valid": True, "events": len(events), "run_ids": run_ids}, indent=2))
        return 0
    if args.command == "redact":
        content = Path(args.input).read_text(encoding="utf-8")
        Path(args.output).write_text(redact_text(content), encoding="utf-8")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
