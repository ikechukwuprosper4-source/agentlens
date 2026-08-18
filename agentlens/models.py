"""Trace event models for AgentLens."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import json
from typing import Any, Dict, Iterable


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Event:
    event: str
    run_id: str
    timestamp: str = field(default_factory=utc_now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    data: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), sort_keys=True, ensure_ascii=False)

    @classmethod
    def from_dict(cls, value: Dict[str, Any]) -> "Event":
        required = {"event", "run_id"}
        missing = required - value.keys()
        if missing:
            raise ValueError(f"missing required fields: {', '.join(sorted(missing))}")
        return cls(
            event=str(value["event"]),
            run_id=str(value["run_id"]),
            timestamp=str(value.get("timestamp") or utc_now()),
            metadata=dict(value.get("metadata") or {}),
            data=dict(value.get("data") or {}),
        )


def read_events(lines: Iterable[str]) -> list[Event]:
    events: list[Event] = []
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            events.append(Event.from_dict(json.loads(line)))
        except (json.JSONDecodeError, ValueError) as exc:
            raise ValueError(f"invalid trace line {number}: {exc}") from exc
    return events
