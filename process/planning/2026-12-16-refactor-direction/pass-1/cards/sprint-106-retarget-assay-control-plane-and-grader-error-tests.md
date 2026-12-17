# Sprint 106 — `research/tests/assay/test_assay_control_plane.py` and `research/tests/assay/test_assay_grader_error_and_qualifiers.py` import from the new places

```yaml
---
id: 106
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the one import in each of `research/tests/assay/test_assay_control_plane.py` and `research/tests/assay/test_assay_grader_error_and_qualifiers.py` that names `substrate.producer.definition`, so each names `substrate.producer`. The property to check: neither file contains `producer.definition`, and both still collect and pass the same ten tests.

## prerequisites

- 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/assay/test_assay_control_plane.py` (163 lines)
- `research/tests/assay/test_assay_grader_error_and_qualifiers.py` (136 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the two import lines below change; each file keeps its line count (163 and 136).
- No test is removed, skipped or renamed: each file keeps its five test functions.
- The imports of `research.assay`, `research.assay.oracle`, `substrate.evaluation.assay_format`, `substrate.models.*`, `substrate.termination.recipes` and `substrate.topology.definition` stay; none of those modules moves in chunk 1.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_control_plane.py`
- `research/tests/assay/test_assay_grader_error_and_qualifiers.py`

### Steps

1. In `research/tests/assay/test_assay_control_plane.py`, change line 34.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

2. In `research/tests/assay/test_assay_grader_error_and_qualifiers.py`, change line 31.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition' research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' research/tests/assay/test_assay_control_plane.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' research/tests/assay/test_assay_grader_error_and_qualifiers.py` prints `1`.
- `test "$(wc -l < research/tests/assay/test_assay_control_plane.py)" -eq 163 && test "$(wc -l < research/tests/assay/test_assay_grader_error_and_qualifiers.py)" -eq 136` returns 0.
- `grep -cE '^(async )?def test_' research/tests/assay/test_assay_control_plane.py` prints `5`; the same for `research/tests/assay/test_assay_grader_error_and_qualifiers.py` prints `5`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py -q`

No `mypy` command: both changed files are under `research/tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py -q` reports `10 passed`. Both run their topologies with `DeterministicResponder`; no network or model is used.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `producer.definition`, both pass their ten tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk; the first two of the five under `research/tests/` (inventory, "Outside the chunk").
- The pytest command names the two files by path from the repository root, as card 122's `--collect-only` over `research/tests` does; at `bac064fc` it runs from there with the repository's configuration.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
