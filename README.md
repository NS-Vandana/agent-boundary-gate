# BoundaryCheck — Deterministic AST Repo Boundary & CI Gate

**Make architectural boundaries checkable, not just documented.**

Pointing AI coding agents (Claude Code, Cursor, Copilot) at repositories with ambiguous module boundaries accelerates architectural drift. **BoundaryCheck** is a zero-dependency, 100% local-first static AST gate that enforces module contracts in CI/CD—failing the build (`exit 1`) the moment an agent or developer crosses a forbidden layer boundary.

## Why Deterministic Boundaries?
- **Zero Data Leakage / Sovereign Execution:** Uses Python's built-in `ast` module. Zero source code leaves your machine or hits external LLM APIs.
- **Checkable Contracts (`contracts.json`):** Architectural rules live inside the repo and block pull requests automatically via GitHub Actions.
- **Agent-Readiness Telemetry:** Computes a deterministic 0–100 score across layer isolation, public type contracts, and file context-window bloat.

## Quickstart
```bash
python boundarycheck.py /path/to/your/repo