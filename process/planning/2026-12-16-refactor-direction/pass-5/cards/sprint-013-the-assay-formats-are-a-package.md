---
id: 013
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 013 — the assay formats are a package of their own

## scope

`src/substrate/evaluation/` becomes `src/substrate_assays/`. Every import of it in this repository and every setting that names it follow in the same commit. `substrate.evaluation.assay_format` stays as a re-export for substrate-ui.

## prerequisites

- 010 (changes `pyproject.toml`)
- 011, 012 (the gates read the new package, and the structure test compares it with its tree)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The packages that leave"
- `pyproject.toml`, as card 010 leaves it
- `src/substrate/evaluation/__init__.py`
- `src/substrate/evaluation/assay_format.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `assay_format.py` moves without a change.
- `from substrate.evaluation.assay_format import …` gives the same objects as the new path.
- The core imports nothing of the new package.

## artifact contract

### Files created

- `src/substrate_assays/__init__.py` and `src/substrate_assays/assay_format.py`, by `git mv`
- `src/substrate_assays/py.typed`, empty (PEP 561)
- `src/substrate/evaluation/__init__.py` and `src/substrate/evaluation/assay_format.py`, the old path

### Files modified

- `pyproject.toml`
- every file that imports `substrate.evaluation`, by the command of step 2: 25 files under `research/`

### Edits

Run from the root of the repository, in this order.

1. The move:

```
git mv src/substrate/evaluation src/substrate_assays
touch src/substrate_assays/py.typed
```

2. The imports:

```
git grep -lz 'substrate\.evaluation' -- '*.py' |
  xargs -0 perl -pi -e 's/\bsubstrate\.evaluation\b/substrate_assays/g'
```

3. **`src/substrate_assays/__init__.py`**, lines 3–7. Old:

```python
"""Exports the file formats, verdicts and failure reasons the research assays share."""

# NOTE: Why are there so many empty inits? what rules are we breaking? Then why is this called
# evaluation, what could it be called that is better.
from .assay_format import (
```

New:

```python
"""The formats of an assay's result files, with the verdicts and the reasons of a failure."""

from .assay_format import (
```

4. **`src/substrate/evaluation/__init__.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `substrate_assays`, kept for the modules that still import it."""

__all__ = ["assay_format"]
```

5. **`src/substrate/evaluation/assay_format.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `substrate_assays.assay_format`, kept for the modules that still import it."""

from substrate_assays.assay_format import (
    CODING_ASSAY_KIND,
    REASON_CONTAINER_CRASHED,
    REASON_DOCKER_ERROR,
    REASON_FIREWALL_VIOLATION,
    REASON_GIT_ERROR,
    REASON_HARNESS_ERROR,
    REASON_RATE_LIMITED,
    REASON_TIMED_OUT,
    REPORT_FILE_NAME,
    SWEBENCH_ASSAY_KIND,
    CellSource,
    ReportFile,
    Verdict,
    classify_reason_string,
    provenance_status,
    read_cases_sidecar,
    read_meta,
    read_report,
    read_rows,
    report_path,
    write_report,
)

__all__ = [
    "CODING_ASSAY_KIND",
    "REASON_CONTAINER_CRASHED",
    "REASON_DOCKER_ERROR",
    "REASON_FIREWALL_VIOLATION",
    "REASON_GIT_ERROR",
    "REASON_HARNESS_ERROR",
    "REASON_RATE_LIMITED",
    "REASON_TIMED_OUT",
    "REPORT_FILE_NAME",
    "SWEBENCH_ASSAY_KIND",
    "CellSource",
    "ReportFile",
    "Verdict",
    "classify_reason_string",
    "provenance_status",
    "read_cases_sidecar",
    "read_meta",
    "read_report",
    "read_rows",
    "report_path",
    "write_report",
]
```

6. **`pyproject.toml`**. Each old text stands as often as the step says.

The wheel. Old:

```toml
packages = ["src/substrate", "examples"]
```

New:

```toml
packages = ["src/substrate", "src/substrate_assays", "examples"]
```

The source distribution. Old:

```toml
include = [
  "src/substrate",
```

New:

```toml
include = [
  "src/substrate",
  "src/substrate_assays",
```

The ignore of the old folder goes; no code finds anything in the new one:

```toml
"src/substrate/evaluation/**" = ["ANN401"]
```

mypy. Old:

```toml
files = ["src/substrate", "examples"]
```

New:

```toml
files = ["src/substrate", "src/substrate_assays", "examples"]
```

The import contracts, their packages. Old:

```toml
root_packages = ["substrate", "examples"]
```

New:

```toml
root_packages = ["substrate", "substrate_assays", "examples"]
```

The row of the helpers in the first contract. Old:

```
substrate.producer.error_to_event | substrate.evaluation.assay_format"
```

New:

```
substrate.producer.error_to_event"
```

The `forbidden_modules` of the second contract; the line goes:

```toml
  "substrate.evaluation.assay_format",
```

The `source_modules` of "general computation imports no adapters, concrete topologies, examples or research" and of "production code imports no test support". Old, once in each:

```
"substrate.record.replay", "substrate.evaluation.assay_format", "substrate.conformance"
```

New, in the first:

```
"substrate.record.replay", "substrate.conformance"
```

New, in the second:

```
"substrate.record.replay", "substrate_assays", "substrate.conformance"
```

The contract "public package does not import the examples, private UI or research". Old:

```toml
source_modules = ["substrate"]
forbidden_modules = ["examples", "topologies",
```

New:

```toml
source_modules = ["substrate", "substrate_assays"]
forbidden_modules = ["examples", "topologies",
```

One contract is added, above "examples do not import CLI". Old:

```toml
[[tool.importlinter.contracts]]
name = "examples do not import CLI"
```

New:

```toml
[[tool.importlinter.contracts]]
name = "the packages beside the core stand in layers, and the core imports none of them"
type = "layers"
layers = [
  "examples",
  "substrate_assays",
  "substrate",
]
ignore_imports = [
  "substrate.evaluation.* -> substrate_assays.*",
]

[[tool.importlinter.contracts]]
name = "examples do not import CLI"
```

7. The format, because a shorter name can change where a line breaks:

```
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --locked --extra dev --python 3.12 ruff format
```

### Content assertions

- The package is compared with its tree in the form, and passes:

```
uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py -k "beside_the_core and substrate_assays"
```

- The comparison fails for a module the tree does not list, and for a file it lists that is not there. Each command puts the package back as it was and exits 0 only when pytest exits 1:

```
sh -c 'touch src/substrate_assays/stray.py; uv run --locked --extra dev --python 3.12 pytest -q tests/test_structure.py -k "beside_the_core and substrate_assays"; code=$?; rm src/substrate_assays/stray.py; test "$code" -eq 1'
sh -c 'rm src/substrate_assays/py.typed; uv run --locked --extra dev --python 3.12 pytest -q tests/test_structure.py -k "beside_the_core and substrate_assays"; code=$?; touch src/substrate_assays/py.typed; test "$code" -eq 1'
```

- `sh -c '! git grep -n "substrate\.evaluation" -- ":(exclude)process" ":(exclude)pyproject.toml"'`
- `sh -c 'test "$(grep -c "substrate.evaluation" pyproject.toml)" -eq 1'`
- The old path gives the objects of the new one:

```
uv run --locked --extra dev --python 3.12 python -c '
import substrate.evaluation.assay_format as old, substrate_assays.assay_format as new
assert all(getattr(old, name) is getattr(new, name) for name in old.__all__)
'
```

### Command exit codes

- `uv lock --check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check src research` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src research` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,INP001,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 src/substrate_assays` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py research/tests/assay research/tests/swebench/test_grade_producer.py research/tests/swebench/test_assay_swebench.py research/tests/swebench/test_harness_events.py research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_solve_and_grade_topology.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: the old face lists its one module and imports nothing.
- 9: the new contract states the layers the form gives, for the packages there are so far.

## done criteria

The package holds exactly the files of its tree in the form. The module is defined once, there, and only the old path names `substrate.evaluation`.

## notes

A folder that moves whole moves in one card (`CHUNKS.md`). Comment 17 asked what the package could better be called; the form answers it, and the comment goes.

`py.typed`: PEP 561 asks for the marker in each package that is typed, and the one in `src/substrate/` speaks only for `substrate`. Without it the types the app reads today would be lost. The plan allows the file to be empty.

The line of `ignore_imports` is the old path reading the new one. `closing` takes it out with the old path.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One folder moves whole, one concept.
