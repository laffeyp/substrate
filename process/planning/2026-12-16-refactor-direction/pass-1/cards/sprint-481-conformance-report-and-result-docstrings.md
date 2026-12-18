# Sprint 481 — the conformance report and result modules open with one plain sentence

```yaml
---
id: 481
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Replace the 19-line module docstring of `src/substrate/conformance/report.py` (which cites `§`, "CT-5", "per-wave" and amendments A1 and A1.1) with one plain sentence, and give `src/substrate/conformance/result.py`, which has no docstring, one plain sentence. The property to check: each file's line 3 is the sentence below and the conformance tests pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/conformance/report.py` (97 lines)
- `src/substrate/conformance/result.py` (47 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2 of each file, the license header, are not changed. Neither file has a NOTE comment.
- In `report.py`, lines 22–97 are not changed; in `result.py`, lines 3–47 keep their text and order.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/conformance/report.py`
- `src/substrate/conformance/result.py`

### Steps

1. In `src/substrate/conformance/report.py`, replace lines 3–21, from `"""The 17-check conformance suite — the v1.0 release gate (product §7; CT-5 spine).` to the line holding only `"""`, with this one line:

```python
"""Runs the 17 conformance checks in order and collects their results into one report."""
```

   Line 4 is then blank and line 5 is `from __future__ import annotations`. The file is 79 lines.

2. In `src/substrate/conformance/result.py`, insert this line after line 2 (`# Copyright (C) 2026 Peter Laffey`):

```python
"""The result of one conformance check, its status, and the report of a whole run."""
```

   Line 4 is then the existing blank line and line 5 `from __future__ import annotations`. The file is 48 lines.

### Content assertions

- `sed -n 3p src/substrate/conformance/report.py` prints `"""Runs the 17 conformance checks in order and collects their results into one report."""`.
- `test "$(wc -l < src/substrate/conformance/report.py | tr -d ' ')" = 79` returns 0.
- `sh -c "! grep -qE '§|amendment|wave|CT-5' src/substrate/conformance/report.py"` returns 0.
- `sed -n 3p src/substrate/conformance/result.py` prints `"""The result of one conformance check, its status, and the report of a whole run."""`.
- `test "$(wc -l < src/substrate/conformance/result.py | tr -d ' ')" = 48` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/conformance/report.py src/substrate/conformance/result.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/conformance/report.py src/substrate/conformance/result.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/conformance/report.py src/substrate/conformance/result.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/conformance/test_conformance.py -q`

## observation contract

- The pytest command passes as at `fbddbee4` (6 tests).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open with one plain sentence after the license header, and every command above returns 0.

## notes

- Inventory instances D3 (`report.py`, a docstring citing `§`, a wave and amendments) and D4 (`result.py`, no docstring). Settled 9 of `DECK-chunk-1.md`: the old paragraphs, the three-state description of `Status` among them, go.
- The sentences are 89 and 85 columns; `W505` allows 100.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept (the module description).
