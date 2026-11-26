import ast
import json
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Dict, Any


@dataclass
class Violation:
    file: str
    line: int
    rule: str
    severity: str
    message: str


def load_contracts(contract_path: Path) -> Dict[str, Any]:
    if not contract_path.exists():
        print(f"[ERROR] Contract file not found: {contract_path}", file=sys.stderr)
        sys.exit(2)
    with contract_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def resolve_module_layer(rel_path: Path) -> str:
    parts = rel_path.with_suffix("").parts
    return ".".join(parts)


def extract_imports(tree: ast.AST) -> List[tuple[int, str]]:
    imports: List[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append((node.lineno, alias.name))
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append((node.lineno, node.module))
    return imports


def check_type_hints(tree: ast.AST, rel_file: str) -> List[Violation]:
    violations: List[Violation] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name.startswith("_"):
                continue
            missing_args = [
                arg.arg
                for arg in node.args.args
                if arg.arg != "self" and arg.annotation is None
            ]
            if missing_args or node.returns is None:
                violations.append(
                    Violation(
                        file=rel_file,
                        line=node.lineno,
                        rule="CONTRACT_TYPING",
                        severity="WARNING",
                        message=(
                            f"Public function '{node.name}' lacks explicit type contracts "
                            f"(untyped args: {missing_args or 'none'}, return annotated: {node.returns is not None})."
                        ),
                    )
                )
    return violations


def scan_repository(repo_root: Path, contracts: Dict[str, Any]) -> Dict[str, Any]:
    violations: List[Violation] = []
    files_scanned = 0
    max_lines = contracts.get("max_file_lines", 400)
    check_typing = contracts.get("require_type_hints_on_public_funcs", False)
    layer_rules = contracts.get("layer_contracts", [])

    for py_file in sorted(repo_root.rglob("*.py")):
        if any(part.startswith(".") or part in {"venv", ".venv", "__pycache__", "node_modules"} for part in py_file.parts):
            continue

        rel_path = py_file.relative_to(repo_root)
        rel_str = str(rel_path).replace("\\", "/")
        module_name = resolve_module_layer(rel_path)
        files_scanned += 1

        source = py_file.read_text(encoding="utf-8")
        line_count = len(source.splitlines())

        if line_count > max_lines:
            violations.append(
                Violation(
                    file=rel_str,
                    line=max_lines + 1,
                    rule="CONTEXT_BLOAT",
                    severity="WARNING",
                    message=f"File exceeds {max_lines} lines ({line_count} lines) — high agent context-window drift risk.",
                )
            )

        try:
            tree = ast.parse(source, filename=rel_str)
        except SyntaxError as exc:
            violations.append(
                Violation(
                    file=rel_str,
                    line=exc.lineno or 1,
                    rule="SYNTAX_ERROR",
                    severity="ERROR",
                    message=f"Unparseable Python file: {exc.msg}",
                )
            )
            continue

        for lineno, imported_mod in extract_imports(tree):
            for rule in layer_rules:
                src_prefix = rule["source_prefix"]
                if module_name == src_prefix or module_name.startswith(f"{src_prefix}."):
                    for forbidden in rule["forbidden_imports"]:
                        if imported_mod == forbidden or imported_mod.startswith(f"{forbidden}."):
                            violations.append(
                                Violation(
                                    file=rel_str,
                                    line=lineno,
                                    rule="BOUNDARY_VIOLATION",
                                    severity="ERROR",
                                    message=(
                                        f"Illegal import '{imported_mod}' inside '{src_prefix}' layer. "
                                        f"{rule['reason']}"
                                    ),
                                )
                            )

        if check_typing:
            violations.extend(check_type_hints(tree, rel_str))

    errors = [v for v in violations if v.severity == "ERROR"]
    warnings = [v for v in violations if v.severity == "WARNING"]

    penalty = (len(errors) * 20) + (len(warnings) * 3)
    readiness_score = max(0, 100 - penalty)

    return {
        "files_scanned": files_scanned,
        "agent_readiness_score": readiness_score,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "violations": [asdict(v) for v in violations],
    }


def main() -> None:
    target_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(".").resolve()
    contract_file = target_dir / "contracts.json"
    contracts = load_contracts(contract_file)
    report = scan_repository(target_dir, contracts)

    print(f"\n=== BoundaryCheck Deterministic Audit ({target_dir.name}) ===")
    print(f"Files Scanned        : {report['files_scanned']}")
    print(f"Agent-Readiness Score: {report['agent_readiness_score']}/100")
    print(f"Boundary Errors      : {report['error_count']}")
    print(f"Contract Warnings    : {report['warning_count']}\n")

    for v in report["violations"]:
        print(f"[{v['severity']}] {v['file']}:{v['line']} ({v['rule']}) -> {v['message']}")

    if "--json" in sys.argv:
        Path("boundary_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    if report["error_count"] > 0 or (contracts.get("strict_mode") and report["warning_count"] > 0):
        print("\n[FAILED] Architectural contract violation detected. Pipeline blocked.")
        sys.exit(1)

    print("\n[PASSED] All module boundaries verified.")
    sys.exit(0)


if __name__ == "__main__":
    main()