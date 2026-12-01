---
name: agent-boundary-gate
description: Deterministic AST architectural boundary enforcer and agent-readiness telemetry gate for Python repositories.
---

# Agent Boundary Gate (`boundarycheck.py`)

Run `python boundarycheck.py . --format agent-json` before finishing any Python code change.

- **BG001:** Never import restricted layers statically or dynamically (`importlib.import_module`, `__import__`). Follow `remediation_hint`.
- **BG002:** Never import private submodules (`_internal`, `_helpers`) across layers.
