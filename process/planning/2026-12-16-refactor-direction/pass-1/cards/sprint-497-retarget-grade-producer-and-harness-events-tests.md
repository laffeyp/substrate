WITHDRAWN 2026-12-17 — do not build (plan, pass 1).

# Sprint 497 — `test_grade_producer.py` and `test_harness_events.py` import `substrate.assay_format`

```yaml
---
id: 497
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Change the import of `substrate.evaluation.assay_format` in `research/tests/swebench/test_grade_producer.py` (line 37) and `research/tests/swebench/test_harness_events.py` (line 25) to `substrate.assay_format`. The property to check: neither file names `substrate.evaluation`, and both pass.

## prerequisites

- 485

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/test_grade_producer.py` (79 lines)
- `research/tests/swebench/test_harness_events.py` (64 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the lines named below change; no test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_grade_producer.py`
- `research/tests/swebench/test_harness_events.py`

### Steps

1. `research/tests/swebench/test_grade_producer.py`, line 37 (inside `test_grade_producer_maps_verdict_enum_to_wire_string`, four spaces of indentation).

   Old:

```python
    from substrate.evaluation.assay_format import Verdict as V
```

   New:

```python
    from substrate.assay_format import Verdict as V
```

2. `research/tests/swebench/test_harness_events.py`, line 25 (inside `test_empty_patch_emits_call_fired_then_completed`, four spaces of indentation).

   Old:

```python
    from substrate.evaluation.assay_format import Verdict
```

   New:

```python
    from substrate.assay_format import Verdict
```

### Content assertions

- `sh -c "! grep -q 'substrate.evaluation' research/tests/swebench/test_grade_producer.py research/tests/swebench/test_harness_events.py"` returns 0.
- `sed -n 37p research/tests/swebench/test_grade_producer.py` prints `    from substrate.assay_format import Verdict as V`.
- `sed -n 25p research/tests/swebench/test_harness_events.py` prints `    from substrate.assay_format import Verdict`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_grade_producer.py research/tests/swebench/test_harness_events.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_grade_producer.py research/tests/swebench/test_harness_events.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_grade_producer.py research/tests/swebench/test_harness_events.py -q`

No `mypy` command: the files are under `research/`.

## observation contract

- The pytest command passes as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files import `substrate.assay_format`, and every command above returns 0.

## notes

- Inventory instances I19 and I20.
- `test_harness_events.py:62` holds the assertion message "Sprint 193 wired all five"; a string inside code, outside the docstring concern (as `DECK-chunk-1.md` left such strings), and not this chunk's file.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
