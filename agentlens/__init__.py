"""AgentLens: local-first observability and evaluation for AI agents."""

from .evaluate import evaluate
from .models import Event, read_events
from .recorder import TraceRecorder
from .redact import redact_text, redact_value

__all__ = ["Event", "TraceRecorder", "evaluate", "read_events", "redact_text", "redact_value"]
__version__ = "0.1.0"
