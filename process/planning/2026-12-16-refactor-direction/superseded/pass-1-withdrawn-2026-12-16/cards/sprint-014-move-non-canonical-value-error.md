# Sprint 014 — `NonCanonicalValueError` moves to `src/substrate/exceptions.py`

```yaml
---
id: 014
status: pending
phase: 1
pass_kind: architecture
kind: move
---
```

## scope

Move `class NonCanonicalValueError(ValueError)` from `src/substrate/_support/encoding.py` to the end of `src/substrate/exceptions.py`; `encoding.py` imports it back under the same name. The property to check: `substrate._support.encoding.NonCanonicalValueError is substrate.exceptions.NonCanonicalValueError`.

## prerequisites

- 013

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/_support/encoding.py`
- `src/substrate/exceptions.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- The class keeps its `__init__(self, message, at_path)` and its `at_path` attribute and stays a `ValueError`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/exceptions.py` — append, after two blank lines, the four lines of the class copied from `encoding.py` (from `class NonCanonicalValueError(ValueError):` through `self.at_path = at_path`).
- `src/substrate/_support/encoding.py`:
  - delete those four lines and the two blank lines after them;
  - insert the line `from ..exceptions import NonCanonicalValueError as NonCanonicalValueError` directly above the line `from .limits import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN`.

### Content assertions

- `grep -c "^class NonCanonicalValueError" src/substrate/exceptions.py` prints `1`; the same `grep` on `src/substrate/_support/encoding.py` prints `0`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.exceptions as n, substrate._support.encoding as o; assert o.NonCanonicalValueError is n.NonCanonicalValueError"` returns 0.

### Command exit codes

Each command is run as `uv run --locked --extra dev --python 3.12 <command>`.

- `python -m pytest tests/record/test_encoding.py tests/kernel/test_robustness_ingestion.py -q` returns 0
- `ruff check .` returns 0
- `ruff format --check .` returns 0
- `mypy` returns 0
- `lint-imports` returns 0

## observation contract

`uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line is `12 of 12 records match their committed form`. No record changes.

## done criteria

`NonCanonicalValueError` is defined once, in `exceptions.py`, and `encoding.py` raises that class.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; no UI, no SDK.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] `pass_kind: architecture`: the observation contract names the run-record comparison.
- [x] Sprint sweet spot honored: 2 files changed, one concept.
