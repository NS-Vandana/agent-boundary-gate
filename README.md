# BoundaryCheck (`agent-boundary-gate`) — Deterministic AST Repo Boundary & CI Gate

**Make architectural boundaries checkable, not just documented.**

Pointing AI coding agents (Claude Code, Cursor, Codex CLI, Copilot) at repositories with ambiguous module boundaries accelerates architectural drift. **BoundaryCheck** is a zero-dependency, 100% local-first static AST gate that enforces module contracts in CI/CD and agent `PostToolUse` hooks—failing the build (`exit 1`) the moment an agent or developer crosses a forbidden layer boundary.

---

## Why Deterministic Boundaries?

* **Zero Data Leakage / Sovereign Execution:** Uses Python's built-in `ast` module. Zero source code leaves your machine or hits external LLM APIs.
* **Checkable Contracts (`contracts.json`):** Architectural rules live inside the repo and block pull requests automatically via GitHub Actions and SARIF Code Scanning.
* **Zero-Bypass AST Enforcement (`BG001` & `BG002`):** Catches static imports (`import db.queries`), dynamic reflection evasion (`importlib.import_module("db.queries")`, `__import__`), and cross-layer private submodule reach-ins (`_internal`).
* **Agent-Readiness Telemetry (0–100 Score):** Computes a deterministic score across **Layer Isolation (50%)**, **Public Type Contracts (25%)**, and **File Context-Window Size (25%)**.

---

## Quickstart (60 Seconds)

Run BoundaryCheck against any Python repository with zero external dependencies:

```bash
python boundarycheck.py /path/to/your/repo

```

### Minimal `contracts.json`
```json
{
  "forbid_private_submodules": true,
  "max_file_lines": 400,
  "layers": {
    "ui": ["ui/*"],
    "api": ["api/*"],
    "db": ["db/*"]
  },
  "allow": {
    "ui": ["api"],
    "api": ["db"],
    "db": []
  }
}
```

---

## Advanced Capabilities (v2.0.0)

| Capability | CLI Flag | Purpose |
| :--- | :--- | :--- |
| **Agent Self-Healing JSON** | `--format agent-json` | Emits structured violations with `remediation_hint` mediator paths and 0–100 telemetry for AI coding agents. |
| **GitHub Code Scanning** | `--format sarif` | Outputs SARIF v2.1.0 for inline Pull Request annotations via `github/codeql-action/upload-sarif@v3`. |
| **Architecture Drift Graph** | `--emit-mermaid arch.mmd` | Generates a live Mermaid dependency graph highlighting allowed edges vs. `VIOLATION` edges. |
| **Quality Threshold Gate** | `--min-score 80` | Fails CI (`exit 1`) if overall Agent-Readiness telemetry drops below your threshold. |

### AI Coding Agent Integration (`PostToolUse` Hook)
Wire `boundarycheck.py` into Claude Code or `sentinel-agents` so agents self-correct architectural violations before human review:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "python boundarycheck.py . --format agent-json"
          }
        ]
      }
    ]
  }
}
```

---

## Rule Reference

* **`BG000` (Parse / Syntax Gate):** Fails immediately if unparseable Python syntax prevents deterministic AST verification.
* **`BG001` (Cross-Layer Boundary Violation):** Blocks forbidden static and dynamic (`importlib.import_module`, `__import__`) imports across layers and computes allowed mediator layers.
* **`BG002` (Private Submodule Encapsulation):** Blocks cross-layer imports into `_private` submodules so layers communicate strictly through public interfaces.

---

## License

MIT License — see [LICENSE](LICENSE) for details.