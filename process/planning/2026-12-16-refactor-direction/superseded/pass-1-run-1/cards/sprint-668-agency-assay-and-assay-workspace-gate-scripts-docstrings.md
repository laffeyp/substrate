# Sprint 668 — `research/scripts/agency_assay.py` and `research/scripts/assay_workspace_gate.py` open with one plain sentence

```yaml
---
id: 668
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4` as card 527 leaves `research/scripts/agency_assay.py`: 527 changes line 32, an import, in place, and keeps the file's 248 lines. No card changes `research/scripts/assay_workspace_gate.py`.

## scope

Replace the module docstrings of `research/scripts/agency_assay.py` (lines 4–17, which cite "RESEARCH R-13") and `research/scripts/assay_workspace_gate.py` (lines 3–10, which call it the "Step-1 anti-fake gate" of an old plan) with one plain sentence each, saying what the script does. The property to check: each file's module docstring is the one line below, cites no research item or plan step, and both scripts compile.

## prerequisites

- 527 (`agency_assay.py` as it leaves it)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/scripts/agency_assay.py` (248 lines, after card 527)
- `research/scripts/assay_workspace_gate.py` (65 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; line 1 of `agency_assay.py` (`#!/usr/bin/env python`) and both licence headers stay, and no code changes.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/agency_assay.py`
- `research/scripts/assay_workspace_gate.py`

### Steps

1. In `research/scripts/agency_assay.py`, replace lines 4–17 (fourteen lines, from `"""Agency assay — run one task across models and score each run's TRAJECTORY, not its artifact.` to the closing `"""`) with this line:

```python
"""Runs tool-loop tasks across Ollama models and prints each run's agency score."""
```

   Line 5 is then blank and line 6 `from __future__ import annotations`. The file is then 235 lines.

2. In `research/scripts/assay_workspace_gate.py`, replace lines 3–10 (eight lines, from `"""Step-1 anti-fake gate: the GOLD patch, round-tripped through the NEW workspace seam, must grade` to the closing `"""`) with this line:

```python
"""Checks that the gold flask-4045 patch, taken through the workspace diff, grades as resolved."""
```

   Line 4 is then blank and line 5 `import subprocess`. The file is then 58 lines.

### Content assertions

- `sed -n 4p research/scripts/agency_assay.py` prints `"""Runs tool-loop tasks across Ollama models and prints each run's agency score."""`.
- `sed -n 1p research/scripts/agency_assay.py` prints `#!/usr/bin/env python`.
- `sed -n 3p research/scripts/assay_workspace_gate.py` prints `"""Checks that the gold flask-4045 patch, taken through the workspace diff, grades as resolved."""`.
- `test -z "$(sed -n 5p research/scripts/agency_assay.py)" && test -z "$(sed -n 4p research/scripts/assay_workspace_gate.py)"` returns 0.
- `test "$(wc -l < research/scripts/agency_assay.py | tr -d ' ')" = 235 && test "$(wc -l < research/scripts/assay_workspace_gate.py | tr -d ' ')" = 58` returns 0.
- `sh -c "! grep -nE 'RESEARCH|R-13|Step-1' research/scripts/agency_assay.py research/scripts/assay_workspace_gate.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/agency_assay.py research/scripts/assay_workspace_gate.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/agency_assay.py research/scripts/assay_workspace_gate.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/agency_assay.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/assay_workspace_gate.py`

No pytest command: no test imports either script (`git grep -lE 'agency_assay|assay_workspace_gate' -- '*.py'` prints only `research/scripts/agency_assay.py`, which names itself in its usage text before this card). `assay_workspace_gate.py` imports `datasets`, which the dev environment does not install, and needs git and Docker; `agency_assay.py` needs a live Ollama. No `mypy` command: the files are under `research/`.

## observation contract

- Both `py_compile` commands exit 0 and print nothing.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each script opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, rows B-13 and B-14 (docstrings that cite a research item, or a step of an old plan, as deck Settled G2 and G3 count them). Old paragraphs go (chunk 1 Settled 9).
- `agency_assay.py` passes `description=__doc__` to its `ArgumentParser`; `--help` then prints the new sentence in place of the old usage paragraph. Each option keeps its own `help` text.
- Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
