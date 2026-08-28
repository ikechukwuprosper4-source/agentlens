import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from agentlens import TraceRecorder, evaluate, read_events, redact_text
from agentlens.cli import main


class AgentLensTests(unittest.TestCase):
    def test_recorder_writes_and_reads_jsonl(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trace.jsonl"
            recorder = TraceRecorder(path, run_id="test-run")
            recorder.start(agent="demo")
            recorder.tool_call("lookup", arguments={"q": "hello"}, result={"ok": True})
            recorder.finish(status="success")
            events = read_events(path.read_text(encoding="utf-8").splitlines())
            self.assertEqual([item.event for item in events], ["run_started", "tool_call", "run_finished"])
            self.assertEqual(events[1].data["name"], "lookup")

    def test_evaluation_passes(self):
        events = read_events([
            json.dumps({"event": "run_started", "run_id": "r"}),
            json.dumps({"event": "tool_call", "run_id": "r", "data": {"output": "hello"}}),
            json.dumps({"event": "run_finished", "run_id": "r"}),
        ])
        report = evaluate(events, {"required_events": ["tool_call"], "max_errors": 0, "output_contains": ["hello"]})
        self.assertTrue(report["passed"])

    def test_evaluation_fails_on_errors(self):
        events = read_events([
            json.dumps({"event": "run_started", "run_id": "r"}),
            json.dumps({"event": "error", "run_id": "r", "data": {"message": "bad"}}),
        ])
        report = evaluate(events, {"max_errors": 0})
        self.assertFalse(report["passed"])

    def test_redaction(self):
        value = "api_key=secret-value sk-12345678901234567890"
        result = redact_text(value)
        self.assertNotIn("secret-value", result)
        self.assertNotIn("sk-12345678901234567890", result)
        self.assertIn("REDACTED", result)

    def test_validate_command(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trace.jsonl"
            path.write_text(json.dumps({"event": "run_started", "run_id": "r"}) + "\n", encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                code = main(["validate", str(path)])
            self.assertEqual(code, 0)
            self.assertIn('"valid": true', output.getvalue())


if __name__ == "__main__":
    unittest.main()
