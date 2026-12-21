---
id: 877
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 877 — a baseline is read and written in one place

*Committed in substrate-ui.*

## scope

`baselines/entries.py` gains the reading and the writing of a baseline's file, and one way to apply a change. `fold_entries.py` reads and writes through it, in named steps. Cards 878 and 879 bring the three checks to it.

## prerequisites

- 876

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/checks/baselines/entries.py`
- `scripts/checks/fold_entries.py`
- `scripts/checks/check_complexity.py` and `check_dead_code.py`, `load_baseline` and `write_baseline`
- `tests/test_fold_entries.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A fold writes the same bytes, prints the same line and deletes the same files.
- `ENTRIES`, `entry_files`, `load_entries`, `merged`, `merged_keyed`, `apply_products`, `entries_without_files`, `BASELINES`, `COUNT_NAMES`, `PRODUCT_LIST` and `main` keep their names, which the tests and the checks use.

## artifact contract

### Files created

- none

### Files modified

- `scripts/checks/baselines/entries.py`
- `scripts/checks/fold_entries.py`

### Edits

1. **`scripts/checks/baselines/entries.py`**, the whole file below its two license lines. New:

```python
"""The baselines of the checks: each shared file, with the changes of `entries/<card>.json` applied
over it."""

import json
from collections.abc import Mapping
from pathlib import Path

from source_files import absolute

ENTRIES = Path(__file__).resolve().parent / "entries"


def entry_files() -> list[Path]:
    return sorted(ENTRIES.glob("*.json"))


def load_entries() -> list[dict]:
    return [json.loads(path.read_text(encoding="utf-8")) for path in entry_files()]


def read_counts(path: Path) -> dict[str, int]:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def read_products(path: Path) -> list[str]:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def write_baseline(path: Path, held: dict[str, int] | list[str]) -> None:
    path.write_text(json.dumps(held, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def apply_changes[Value](
    shared: Mapping[str, Value], changes: Mapping[str, Value | None]
) -> dict[str, Value]:
    changed = {**shared, **changes}
    return {key: value for key, value in changed.items() if value is not None}


def apply_products(shared: list[str], changes: dict[str, list[str]]) -> list[str]:
    removed = set(changes.get("remove", []))
    return sorted((set(shared) - removed) | set(changes.get("add", [])))


def merged[Value](name: str, shared: Mapping[str, Value]) -> dict[str, Value]:
    result = dict(shared)
    for entry in load_entries():
        result = apply_changes(result, entry.get(name, {}))
    return result


def merged_keyed[Value](
    name: str, shared: Mapping[tuple[str, ...], Value], parts: int
) -> dict[tuple[str, ...], Value]:
    flat = merged(name, {"::".join(key): value for key, value in shared.items()})
    return {tuple(key.split("::", parts - 1)): value for key, value in flat.items()}


def entries_without_files(held: dict[str, int]) -> list[str]:
    gone = [path for path in sorted(held) if not absolute(Path(path)).is_file()]
    return [f"{path}: in the baseline but the file is gone; drop its entry" for path in gone]
```

2. **`scripts/checks/fold_entries.py`**, the whole file below its two license lines. New:

```python
"""Fold every card's baseline entry into the shared baselines and product list, then delete it."""

import sys
from pathlib import Path

import check_complexity
import check_dead_code
from baselines.entries import (
    apply_products,
    entry_files,
    load_entries,
    merged,
    read_counts,
    read_products,
    write_baseline,
)

ROOT = Path(__file__).resolve().parents[2]
BASELINES = ROOT / "scripts" / "checks" / "baselines"
COUNT_NAMES = ("file_size", "names", "private_imports")
PRODUCT_LIST = ROOT / "harness" / "library" / "product_imports.json"


def fold_counts() -> None:
    for name in COUNT_NAMES:
        path = BASELINES / f"{name}.json"
        write_baseline(path, merged(name, read_counts(path)))


def fold_products() -> None:
    products = read_products(PRODUCT_LIST)
    for entry in load_entries():
        products = apply_products(products, entry.get("product_imports", {}))
    write_baseline(PRODUCT_LIST, products)


def fold_findings() -> None:
    check_complexity.write_baseline(check_complexity.load_baseline())
    check_dead_code.write_baseline(check_dead_code.load_baseline())


def main() -> int:
    files = entry_files()
    fold_counts()
    fold_products()
    fold_findings()
    for path in files:
        path.unlink()
    print(f"fold_entries: {len(files)} entries folded into the shared baselines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

3. The format:

```
uv run --project . ruff format scripts/checks/baselines/entries.py scripts/checks/fold_entries.py
```

### Content assertions

- With no entry to fold, a fold leaves every baseline as it is: `sh -c 'uv run --project . python scripts/checks/fold_entries.py && git diff --exit-code -- scripts/checks/baselines/file_size.json scripts/checks/baselines/names.json scripts/checks/baselines/private_imports.json scripts/checks/complexity_baseline.json scripts/checks/dead_code_baseline.json harness/library/product_imports.json'`
- The old fold and the new one write the same from one made-up entry. The files are put back at the end:

```
bash -c '
set -eu
kept=$(mktemp -d)
written="scripts/checks/baselines scripts/checks/complexity_baseline.json scripts/checks/dead_code_baseline.json harness/library/product_imports.json"
fold() {
  mkdir -p scripts/checks/baselines/entries
  printf "%s" "{\"names\": {\"substrate-ui/server.py\": 7}, \"file_size\": {\"substrate-ui/gone.ts\": null}, \"complexity\": {\"server.py::made_up\": 12}, \"dead_code\": {\"server.py::unused function::made_up\": \"why\"}, \"product_imports\": {\"add\": [\"src/made_up.ts\"]}}" > scripts/checks/baselines/entries/probe.json
  uv run --project . python scripts/checks/fold_entries.py
  cat scripts/checks/baselines/*.json scripts/checks/*_baseline.json harness/library/product_imports.json > "$kept/$1"
}
cp scripts/checks/baselines/entries.py "$kept/entries.py"; cp scripts/checks/fold_entries.py "$kept/fold_entries.py"
fold new
git checkout HEAD -- $written scripts/checks/fold_entries.py
fold old
git checkout HEAD -- $written
cp "$kept/entries.py" scripts/checks/baselines/entries.py; cp "$kept/fold_entries.py" scripts/checks/fold_entries.py
rm -rf scripts/checks/baselines/entries
cmp "$kept/old" "$kept/new"
grep -q made_up "$kept/new"
'
```

### Command exit codes

- `uv run --project . ruff check scripts/checks` returns 0
- `uv run --project . ruff format --check scripts/checks` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/checks/baselines/entries.py scripts/checks/fold_entries.py` returns 0
- `bash -c 'set +e; out=$(uv run --project . python scripts/checks/check_file_size.py); code=$?; set -e; test "$code" -eq 1; test "$out" = "substrate/research/scripts/assay_swebench_confirmatory.py: 517 lines at 100 columns, over 500"'` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_fold_entries.py tests/test_check_baseline_gates.py tests/test_check_complexity.py tests/test_check_dead_code.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the form of a baseline's file is known in one module.
- 12: the counts and the two keyed baselines share one way to apply a change. Existing parts used: `merged`, `apply_products`, `absolute`.
- 14: the fold names its three steps.

## done criteria

The second assertion passes: the old fold and the new one write the same bytes.

## notes

`apply_counts` is `apply_changes`, because notes pass through it too. An entry's `null` still takes a line out. No baseline holds a `null` of its own.

`check_complexity.py` and `check_dead_code.py` each have a `write_baseline` of their own, with another form of file. Cards 880 and 881 keep them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
