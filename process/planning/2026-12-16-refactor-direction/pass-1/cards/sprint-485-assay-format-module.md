WITHDRAWN 2026-12-17 — do not build (plan, pass 1).

# Sprint 485 — `assay_format.py` at the package root

```yaml
---
id: 485
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `fbddbee4`. No card before this one changes `src/substrate/evaluation/assay_format.py`.

## scope

Move `src/substrate/evaluation/assay_format.py` to `src/substrate/assay_format.py`, give the moved file one plain sentence as its docstring, and leave `src/substrate/evaluation/assay_format.py` as a module that re-exports its 21 names. The property to check: every name in `substrate.evaluation.assay_format.__all__` is the same object as the name in `substrate.assay_format`.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/evaluation/assay_format.py` (115 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- No constant, class or function of the module changes.
- `substrate.evaluation.assay_format` stays importable with all 21 names: 25 files under `research/` and, in substrate-ui, `substrate_boundary.py` import it.
- No file other than the two named below changes. `pyproject.toml` and the importers move in cards 487–500.

## artifact contract

### Files created

- `src/substrate/assay_format.py`

### Files modified

- `src/substrate/evaluation/assay_format.py`

### Steps

1. `git mv src/substrate/evaluation/assay_format.py src/substrate/assay_format.py`. The path `src/substrate/assay_format.py` does not exist at `fbddbee4` (`git ls-files src/substrate/assay_format.py` prints nothing), and no `src/substrate/assay_format/` folder exists.
2. In `src/substrate/assay_format.py`, insert these two lines after line 2 (`# Copyright (C) 2026 Peter Laffey`), before `from __future__ import annotations`:

```python
"""The file format of an assay run: cells, meta, report and cases files, verdicts and reasons."""

```

   Every other line stays. The file is then 117 lines.
3. Create `src/substrate/evaluation/assay_format.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.assay_format` at its old path until the last importer has moved."""

from ..assay_format import (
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

### Content assertions

- `sed -n 3p src/substrate/assay_format.py` prints `"""The file format of an assay run: cells, meta, report and cases files, verdicts and reasons."""`.
- `test "$(wc -l < src/substrate/assay_format.py | tr -d ' ')" = 117` returns 0.
- `sh -c "! grep -qE '^(def |class |[A-Z_]+ = )' src/substrate/evaluation/assay_format.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.assay_format as n, substrate.evaluation.assay_format as o; assert len(o.__all__) == 21 and all(getattr(o, k) is getattr(n, k) for k in o.__all__)"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.assay_format as n; names = {k for k in vars(n) if not k.startswith('_')} - {'annotations', 'enum', 'hashlib', 'json', 'Path', 'Any', 'TypedDict'}; import substrate.evaluation.assay_format as o; assert names == set(o.__all__), names ^ set(o.__all__)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/assay_format.py src/substrate/evaluation/assay_format.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/assay_format.py src/substrate/evaluation/assay_format.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/assay_format.py src/substrate/evaluation/assay_format.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_cells.py research/tests/swebench/test_assay_swebench.py research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/assay/test_assay_coding.py -q`

## observation contract

- The pytest command passes as at `fbddbee4`; the four modules import `substrate.evaluation.assay_format` and reach every one of its names through the re-export.
- No record changes by design. The full suite, `lint-imports` and the project-wide gates run at chunk close (checklist G), not by this card (direction 25). Between this card and 487, `pyproject.toml` still names `substrate.evaluation.assay_format`, which exists, so the contracts keep holding.

## done criteria

`substrate.assay_format` holds the module, `substrate.evaluation.assay_format` re-exports the same 21 objects, and every command above returns 0.

## notes

- Inventory instances P1 (part of comment 17: "why is this called evaluation, what could it be called that is better") and D8 (no module docstring). Placement: deck Settled C3.
- The fifth content assertion fails if a public name of the module is missing from the re-export; the names it subtracts are the module's imports.
- Settled 6 of `DECK-chunk-1.md`: a whole-module re-export lists its names in `__all__`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
