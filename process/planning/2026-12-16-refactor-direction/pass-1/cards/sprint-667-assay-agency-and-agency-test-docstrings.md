# Sprint 667 — `research/assay/agency.py` and `research/tests/assay/test_agency.py` open with one plain sentence

```yaml
---
id: 667
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card changes either file.

## scope

Replace the module docstrings of `research/assay/agency.py` (lines 3–18) and `research/tests/assay/test_agency.py` (lines 3–10), which both cite "RESEARCH R-13/R-16", with one plain sentence each, saying what the file holds. The property to check: each file's module docstring is the one line below, cites no research item, and the agency tests pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/assay/agency.py` (171 lines)
- `research/tests/assay/test_agency.py` (148 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; no code changes, and no test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/agency.py`
- `research/tests/assay/test_agency.py`

### Steps

1. In `research/assay/agency.py`, replace lines 3–18 (sixteen lines, from `"""Agency assay — score the TRAJECTORY of a tool-loop run, not the artifact (RESEARCH R-13/R-16).` to the closing `"""`) with this line:

```python
"""Scores a tool-loop run's trajectory: whether the model wrote, ran and fixed its code."""
```

   Line 4 is then blank and line 5 `from __future__ import annotations`. The file is then 156 lines.

2. In `research/tests/assay/test_agency.py`, replace lines 3–10 (eight lines, from `"""Agency assay scorer — score the trajectory, not the artifact (RESEARCH R-13/R-16).` to the closing `"""`) with this line:

```python
"""Tests the agency scorer's label and score for each shape of tool-loop trajectory."""
```

   Line 4 is then blank and line 5 `from __future__ import annotations`. The file is then 141 lines.

### Content assertions

- `sed -n 3p research/assay/agency.py` prints `"""Scores a tool-loop run's trajectory: whether the model wrote, ran and fixed its code."""`.
- `sed -n 3p research/tests/assay/test_agency.py` prints `"""Tests the agency scorer's label and score for each shape of tool-loop trajectory."""`.
- `test -z "$(sed -n 4p research/assay/agency.py)" && test -z "$(sed -n 4p research/tests/assay/test_agency.py)"` returns 0.
- `test "$(wc -l < research/assay/agency.py | tr -d ' ')" = 156 && test "$(wc -l < research/tests/assay/test_agency.py | tr -d ' ')" = 141` returns 0.
- `sh -c "! grep -nE 'RESEARCH|R-1[36]' research/assay/agency.py research/tests/assay/test_agency.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/assay/agency.py research/tests/assay/test_agency.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay/agency.py research/tests/assay/test_agency.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_agency.py tests/agents/tool_loop/test_tool_loop.py -q`

No `mypy` command: the files are under `research/`.

## observation contract

- The pytest command passes as at `fbddbee4`; `tests/agents/tool_loop/test_tool_loop.py` also imports `research.assay.agency`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, rows B-11 and B-12 (docstrings that cite research items by number, as "review #N" does under deck Settled G3). Old paragraphs go (chunk 1 Settled 9).
- Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
