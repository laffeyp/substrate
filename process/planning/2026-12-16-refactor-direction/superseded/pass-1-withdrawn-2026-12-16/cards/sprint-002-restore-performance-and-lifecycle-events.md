# Sprint 002 — take the NOTE strings out of `conformance/performance.py` and `runtime/lifecycle_events.py`

```yaml
---
id: 002
status: pending
phase: 1
pass_kind: architecture
kind: remove
---
```

## scope

Restore `src/substrate/conformance/performance.py` and `src/substrate/runtime/lifecycle_events.py` to their content at commit `4176a037`. In both files a NOTE string stands between the module docstring and `from __future__ import annotations`, a `SyntaxError`. After this sprint `import substrate` succeeds again and the test suite can run. The NOTE text is copied in `pass-1/INVENTORY.md`. The property to check: `python -c "import substrate, substrate.cli, substrate.conformance.performance"` exits 0.

## prerequisites

- 001

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/conformance/performance.py`
- `src/substrate/runtime/lifecycle_events.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `git diff 4176a037 -- <file>` is empty for both files.
- The twelve lifecycle Structs and `LIFECYCLE_STRUCT_BY_KIND` in `runtime/lifecycle_events.py` are unchanged.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/conformance/performance.py` — run `git checkout 4176a037 -- src/substrate/conformance/performance.py`. This removes lines 29–32 (the string that opens `NOTE: This comment style above is insane.`).
- `src/substrate/runtime/lifecycle_events.py` — run `git checkout 4176a037 -- src/substrate/runtime/lifecycle_events.py`. This removes lines 42–48 (the string that opens `NOTE: This also seems like it could be part of the problem` and the blank lines around it).

### Content assertions

- `git diff --quiet 4176a037 -- src/substrate/conformance/performance.py src/substrate/runtime/lifecycle_events.py` returns 0.
- `grep -c "NOTE:" src/substrate/conformance/performance.py src/substrate/runtime/lifecycle_events.py` prints `0` for both files.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.cli, substrate.conformance.performance"` returns 0
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_lifecycle_structs.py tests/conformance tests/test_public_api.py -q` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/conformance/performance.py src/substrate/runtime/lifecycle_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/conformance/performance.py src/substrate/runtime/lifecycle_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check .` returns 1 and `uv run --locked --extra dev --python 3.12 ruff format --check .` returns 1 until sprint 009 closes (fourteen files still hold NOTE strings). They are graded at sprint 009.

## observation contract

`uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line is `12 of 12 records match their committed form`. No record changes.

## done criteria

`import substrate` succeeds, the lifecycle and conformance tests pass, and the twelve committed records are reproduced.

## notes

The conformance tests are `tests/conformance/test_conformance.py` and `tests/conformance/test_performance.py`. `tests/kernel/test_lifecycle_structs.py` covers the Structs of `runtime/lifecycle_events.py`.

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; no UI, no SDK.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] `pass_kind: architecture`: the observation contract names the run-record comparison.
- [x] Sprint sweet spot honored: 2 files modified, one concept.
