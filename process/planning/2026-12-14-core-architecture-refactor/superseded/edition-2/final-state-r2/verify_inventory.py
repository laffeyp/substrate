"""Verify the frozen core source inventory and exact target ledger."""
from __future__ import annotations
import argparse
import ast
import csv
import hashlib
import json
from pathlib import Path


def rows(path: Path) -> list[dict[str, str]]:
    with path.open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def definitions(path: Path) -> set[str]:
    found: set[str] = set()
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            found.add(node.name)
        elif isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            found.add(node.targets[0].id)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            found.add(node.target.id)
        elif isinstance(node, ast.TypeAlias) and isinstance(node.name, ast.Name):
            found.add(node.name.id)
    return found


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target-root", type=Path)
    args = parser.parse_args()
    folder = Path(__file__).resolve().parent
    repository = folder.parents[3]
    coverage = json.loads((folder / "COVERAGE.json").read_text())
    files = rows(folder / "FILE-STATE.tsv")
    symbols = rows(folder / "SYMBOL-MOVES.tsv")
    current = [r["current_path"] for r in files if r["current_path"]]
    assert len(current) == len(set(current)), "duplicate current file"
    targets = [r["target_path"] for r in files if r["target_path"]]
    assert len(targets) == len(set(targets)), "colliding target files"
    core_targets = set(coverage["target_paths"])
    assert core_targets == {r["target_path"] for r in files if r["scope"] == "core" and r["target_path"]}
    for row in symbols:
        if row["new_owner"]:
            assert row["new_owner"] in core_targets, row
        else:
            assert row["action"] == "remove", row
    if args.target_root:
        for path in core_targets:
            assert (args.target_root / path).is_file(), f"missing target {path}"
        for row in files:
            old, new = row["current_path"], row["target_path"]
            if row["scope"] == "core" and old and old != new and old not in core_targets:
                assert not (args.target_root / old).exists(), f"retired source remains {old}"
        declared = {p for p in core_targets if p.startswith("src/") and p.endswith(".py")}
        actual: set[str] = set()
        for name in ("event", "bus", "producer", "view", "predicate", "trigger", "route", "termination", "topology", "runtime", "errors"):
            actual.update(str(p.relative_to(args.target_root)) for p in (args.target_root / "src/substrate" / name).rglob("*.py"))
        actual.add("src/substrate/__init__.py")
        assert actual == declared, {"extra": sorted(actual-declared), "missing": sorted(declared-actual)}
    else:
        for path in coverage["source_paths"]:
            row = next(r for r in files if r["current_path"] == path)
            assert hashlib.sha256((repository/path).read_bytes()).hexdigest() == row["sha256"], f"source changed {path}"
            declared_symbols = {r["old_symbol"] for r in symbols if r["old_owner"] == path}
            assert definitions(repository/path) == declared_symbols, path
    new_symbols = rows(folder / "TARGET-SYMBOLS.tsv")
    assert all(r["target_path"] in core_targets for r in new_symbols)
    declared_pairs = {(r["target_path"], r["symbol"]) for r in new_symbols}
    api = (folder / "API.py.txt").read_text()
    api_lines = api.splitlines()
    api_owners = {}
    owner = None
    for number, line in enumerate(api_lines, 1):
        if line.startswith("# owner: "):
            owner = "src/substrate/" + line.removeprefix("# owner: ")
        api_owners[number] = owner
    for node in ast.parse(api).body:
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            name = node.name
        elif isinstance(node, ast.TypeAlias):
            name = node.name.id
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            name = node.target.id
        else:
            continue
        owner = api_owners[node.lineno]
        if owner:
            assert (owner, name) in declared_pairs, (owner, name)
    assert "src/substrate/bus/external_input.py" not in core_targets
    assert not any(r["new_owner"] for r in symbols if r["old_owner"] == "src/substrate/runtime/external_event.py")
    for forbidden in ("ExternalInput", "ExternalEvent", "inject_event", "append_at_rest"):
        assert forbidden not in api, forbidden
    for resource in rows(folder / "RESOURCE-COPIES.tsv"):
        assert resource["target_path"] in core_targets, resource
        assert (repository / resource["source_path"]).is_file(), resource
    print(json.dumps({"status": "pass", "mode": "target" if args.target_root else "specification", "core_sources": len(coverage["source_paths"]), "source_symbols": len(symbols), "target_files": len(core_targets), "declared_target_symbols": len(new_symbols)}))


if __name__ == "__main__":
    main()
