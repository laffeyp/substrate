# Sprint 480 — the performance probe opens with one plain sentence

```yaml
---
id: 480
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes `src/substrate/conformance/performance.py`.

## scope

Replace the 25-line module docstring of `src/substrate/conformance/performance.py` (which cites `§`, "amendment A2", "review #5" and "check 15") and the NOTE comment of lines 29–30 with one plain sentence saying which check the file serves. The property to check: line 3 is the sentence below, the file holds no `§`, `amendment`, `NOTE` or `SPEC-CONFIRM`, and the performance tests pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/conformance/performance.py` (120 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, and lines 31–120 (from `from __future__ import annotations` to the end) are not changed.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/conformance/performance.py`

### Steps

1. In `src/substrate/conformance/performance.py`, replace lines 3–30: the docstring that opens `"""The N-PERF-1 reference-shape append-rate probe (product N-PERF-1; technical §18).` and closes with the line `"""` (line 27), the blank line 28, and the two comment lines 29–30:

```python
# NOTE: This comment style above is insane. Very hard to read. Its hard to tell what is in here...
# conformance to what? is this the right place for these files?
```

   with these two lines (a docstring and a blank line):

```python
"""Conformance check 15: measures the append rate of a reference topology against the floor."""

```

   Line 5 is then `from __future__ import annotations`. The file is 94 lines.

### Content assertions

- `sed -n 3p src/substrate/conformance/performance.py` prints `"""Conformance check 15: measures the append rate of a reference topology against the floor."""`.
- `sed -n 5p src/substrate/conformance/performance.py` prints `from __future__ import annotations`.
- `test "$(wc -l < src/substrate/conformance/performance.py | tr -d ' ')" = 94` returns 0.
- `sh -c "! grep -qE '§|amendment|NOTE|SPEC-CONFIRM' src/substrate/conformance/performance.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/conformance/performance.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/conformance/performance.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/conformance/performance.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/conformance/test_performance.py -q`

## observation contract

- The pytest command reports 1 passed and 1 skipped (`SUBSTRATE_PERF_GATE` unset), as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The file opens with one plain sentence naming check 15, the NOTE comment is gone with the docstring it was about, and every command above returns 0.

## notes

- Inventory instances D2 (docstring citing `§` and amendments) and N1 (the Architect's comment 15). The plan carries comment 15 out in pass 1 with "Each file says in one line which check it is", and says "A NOTE comment is removed by the card that carries it out". The comment's question "is this the right place for these files?" is settled in the deck (Settled C1): `conformance/` holds six modules behind one command and stays a package.
- The sentence is 95 columns; `W505` allows 100.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
