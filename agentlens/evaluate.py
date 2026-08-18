"""Transparent, deterministic trace evaluation."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from .models import Event


def _duration_ms(events: list[Event]) -> float | None:
    if len(events) < 2:
        return None
    try:
        start = datetime.fromisoformat(events[0].timestamp)
        end = datetime.fromisoformat(events[-1].timestamp)
    except ValueError:
        return None
    return max(0.0, (end - start).total_seconds() * 1000)


def evaluate(events: list[Event], rules: dict[str, Any]) -> dict[str, Any]:
    names = [item.event for item in events]
    errors = sum(item.event == "error" for item in events)
    duration = _duration_ms(events)
    output_text = " ".join(str(item.data.get("output", "")) for item in events)
    checks: list[dict[str, Any]] = []

    required = list(rules.get("required_events", []))
    for event_name in required:
        passed = event_name in names
        checks.append({"rule": "required_event", "event": event_name, "passed": passed})

    if "max_errors" in rules:
        passed = errors <= int(rules["max_errors"])
        checks.append({"rule": "max_errors", "expected": int(rules["max_errors"]), "actual": errors, "passed": passed})

    if "max_duration_ms" in rules:
        passed = duration is not None and duration <= float(rules["max_duration_ms"])
        checks.append({"rule": "max_duration_ms", "expected": float(rules["max_duration_ms"]), "actual": duration, "passed": passed})

    for phrase in rules.get("output_contains", []):
        passed = str(phrase) in output_text
        checks.append({"rule": "output_contains", "value": phrase, "passed": passed})

    return {
        "passed": all(item["passed"] for item in checks),
        "summary": {"events": len(events), "errors": errors, "duration_ms": duration},
        "checks": checks,
    }
