# Contributing to AgentLens

Thank you for helping improve AgentLens. The project values small, focused changes that make agent behavior easier to inspect and reproduce.

## Guidelines

- Open an issue before large architectural changes.
- Include tests for new behavior and regression fixes.
- Keep the core dependency-free unless a dependency provides a clear, measurable benefit.
- Do not add network calls, telemetry, or trace uploads without an explicit opt-in design and documentation.
- Never include real API keys, private prompts, customer data, or production traces in commits.
- Explain user-visible behavior changes in the pull request description.

## Local checks

```bash
python -m unittest discover -s tests -v
python examples/quickstart.py
agentlens show demo_trace.jsonl
```
