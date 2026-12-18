WITHDRAWN 2026-12-17 — do not build (plan, pass 1).

# Sprint 621 — `research/swebench/confirmatory.py` and `research/scripts/assay_swebench_confirmatory.py` import `substrate.assay_format`

```yaml
---
id: 621
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4`. Card 531 changes `confirmatory.py` line 31: one import becomes two lines, so the file is 398 lines. Line 15, the one this card changes, is the same before and after 531. No other card before this one changes either file; card 157, built at `fbddbee4`, gave the script its docstring.

## scope

Change the import of `substrate.evaluation.assay_format` in `research/swebench/confirmatory.py` (line 15) and `research/scripts/assay_swebench_confirmatory.py` (line 22) to `substrate.assay_format`. The property to check: neither file names `substrate.evaluation`, and the tests that import or read them pass.

## prerequisites

- 485
- 531 (only for the line count below)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/swebench/confirmatory.py` (397 lines at `fbddbee4`, 398 after card 531)
- `research/scripts/assay_swebench_confirmatory.py` (416 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the two lines named below change. In `confirmatory.py` the seven imported names on lines 16–22 and the closing `)` on line 23 stay. In the script the trailing `  # noqa: E402` stays.
- No test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/confirmatory.py`
- `research/scripts/assay_swebench_confirmatory.py`

### Steps

1. `research/swebench/confirmatory.py`, line 15, the first line of a parenthesized import of seven names.

   Old:

```python
from substrate.evaluation.assay_format import (
```

   New:

```python
from substrate.assay_format import (
```

2. `research/scripts/assay_swebench_confirmatory.py`, line 22.

   Old:

```python
from substrate.evaluation.assay_format import Verdict  # noqa: E402
```

   New:

```python
from substrate.assay_format import Verdict  # noqa: E402
```

### Content assertions

- `sh -c "! grep -q 'substrate.evaluation' research/swebench/confirmatory.py research/scripts/assay_swebench_confirmatory.py"` returns 0.
- `sed -n 15p research/swebench/confirmatory.py` prints `from substrate.assay_format import (`.
- `sed -n 22p research/scripts/assay_swebench_confirmatory.py` prints `from substrate.assay_format import Verdict  # noqa: E402`.
- `test "$(wc -l < research/swebench/confirmatory.py | tr -d ' ')" = 398 && test "$(wc -l < research/scripts/assay_swebench_confirmatory.py | tr -d ' ')" = 416` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/confirmatory.py research/scripts/assay_swebench_confirmatory.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/confirmatory.py research/scripts/assay_swebench_confirmatory.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/assay_swebench_confirmatory.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_confirmatory_runner_exception_scope.py research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_image_pull_events.py research/tests/swebench/test_per_cell_timeout.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: the files are under `research/`.

## observation contract

- The pytest command passes as at `fbddbee4`. `test_confirmatory_runner_exception_scope.py` and `test_log_projection_oracle_producer_failed.py` import `research.swebench.confirmatory`; the other two read the script's source by path, so `py_compile` checks that the script still parses.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files import `substrate.assay_format`, and every command above returns 0.

## notes

- Inventory instances I23 and I24 of `DECK-chunk-2-conformance-installation-evaluation.md` (row 499 there).
- `confirmatory.py` has no module docstring at `fbddbee4`; card 629 gives it one and runs after this card. This card changes no line count, so 629's line numbers hold either way.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
