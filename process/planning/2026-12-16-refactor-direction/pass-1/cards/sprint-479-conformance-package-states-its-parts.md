# Sprint 479 — `conformance/__init__.py` states the package's parts

```yaml
---
id: 479
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: package statement. Written against substrate `fbddbee4`. No card before this one changes `src/substrate/conformance/__init__.py`.

## scope

Replace the docstring-only `src/substrate/conformance/__init__.py` with a file that opens with one plain sentence, imports the package's four public names and lists them in `__all__`. The property to check: `substrate.conformance.__all__` is `["CheckResult", "ConformanceReport", "Status", "run_conformance"]`, each the same object as in its submodule, and the conformance tests pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/conformance/__init__.py` (4 lines)
- `src/substrate/conformance/report.py` (97 lines; read only, for `run_conformance`)
- `src/substrate/conformance/result.py` (47 lines; read only, for the three classes)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed.
- No module other than `src/substrate/conformance/__init__.py` changes. `src/substrate/cli/conformance.py` and the tests keep importing `substrate.conformance.report` and `substrate.conformance.result`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/conformance/__init__.py`

### Steps

1. Replace the whole content of `src/substrate/conformance/__init__.py`.

   Old (lines 1–4):

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The conformance suite (product §7) — the v1.0 release gate and its hardware-sensitive perf
floor."""
```

   New (8 lines):

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The 17 release-gate checks behind `substrate conformance`, and the report they produce."""

from .report import run_conformance
from .result import CheckResult, ConformanceReport, Status

__all__ = ["CheckResult", "ConformanceReport", "Status", "run_conformance"]
```

### Content assertions

- `sed -n 3p src/substrate/conformance/__init__.py` prints `"""The 17 release-gate checks behind `substrate conformance`, and the report they produce."""`.
- `sh -c "! grep -q '§' src/substrate/conformance/__init__.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.conformance as c, substrate.conformance.report as r, substrate.conformance.result as s; assert c.__all__ == ['CheckResult', 'ConformanceReport', 'Status', 'run_conformance']; assert c.run_conformance is r.run_conformance and c.Status is s.Status and c.CheckResult is s.CheckResult and c.ConformanceReport is s.ConformanceReport"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/conformance/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/conformance/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/conformance/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/conformance/test_conformance.py tests/library/test_composition.py -q`

## observation contract

- The pytest command passes as at `fbddbee4`. `tests/conformance/test_conformance.py` patches `substrate.conformance.run_checks.replay` by attribute; the package import loads the same module object, so the patch still reaches `check_6_replay_roundtrip`.
- No record changes by design. The full suite, `lint-imports` and `substrate conformance --no-perf` run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`substrate.conformance` states its four public names in `__all__`, its file opens with one plain sentence, and every command above returns 0.

## notes

- Inventory instances E1 (an `__init__.py` with no import and no `__all__`) and D1 (a docstring citing `§`). One card, because Settled 5 of `DECK-chunk-1.md` has the card that refills a file write its description.
- The import chain `report` → `record_checks` → `run_checks` → `substrate.embedded`, `substrate.runtime` and the record modules is the one `substrate.cli.conformance` already loads; no core module imports `substrate.conformance` (pyproject contract "core implementations remain closed to helpers and higher layers"), so the eager import adds no cycle.
- The sentence is 93 columns; `W505` allows 100.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
