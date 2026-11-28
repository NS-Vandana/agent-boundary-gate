---
name: agent-boundary-gate
description: Deterministic Python AST repository boundary enforcer and CI gate that prevents AI coding agents from violating architectural module import contracts.
---

# Agent-Boundary-Gate AST Guardrail

Use this skill whenever an AI coding agent modifies Python modules or adds imports before committing code.

## Execution Workflow
1. Run the deterministic AST boundary auditor against your repository and `contracts.json`:

    python boundarycheck.py . --contracts contracts.json

2. Inspect the exit code and Architecture Health Score:
   - Exit Code 0 (100/100): All architectural import boundaries respected.
   - Exit Code 1 (FAIL): Refactor forbidden cross-layer imports flagged in the violation report and re-run before committing.
