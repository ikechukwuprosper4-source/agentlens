"""Local JSONL trace recording helpers."""
from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
import uuid
from typing import Any, Iterator

from .models import Event


class TraceRecorder:
    """Append-only local recorder for one agent run."""

    def __init__(self, path: str | Path, run_id: str | None = None):
        self.path = Path(path)
        self.run_id = run_id or uuid.uuid4().hex
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def emit(self, event: str, *, metadata: dict[str, Any] | None = None, **data: Any) -> Event:
        item = Event(event=event, run_id=self.run_id, metadata=metadata or {}, data=data)
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(item.to_json() + "\n")
        return item

    def start(self, **data: Any) -> Event:
        return self.emit("run_started", **data)

    def finish(self, **data: Any) -> Event:
        return self.emit("run_finished", **data)

    @contextmanager
    def step(self, name: str, **data: Any) -> Iterator[None]:
        self.emit("step_started", name=name, **data)
        try:
            yield
        except Exception as exc:
            self.emit("error", step=name, error_type=type(exc).__name__, message=str(exc))
            raise
        else:
            self.emit("step_finished", name=name)

    def tool_call(self, name: str, *, arguments: Any = None, result: Any = None, **data: Any) -> Event:
        return self.emit("tool_call", name=name, arguments=arguments, result=result, **data)

    def model_call(self, model: str, *, prompt_tokens: int = 0, completion_tokens: int = 0, **data: Any) -> Event:
        return self.emit("model_call", model=model, prompt_tokens=prompt_tokens, completion_tokens=completion_tokens, **data)
