# Sprint 082 — `tests/kernel/test_failure_frames.py` and `tests/kernel/test_inject_event.py` import from the new places

```yaml
---
id: 082
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the three imports in `tests/kernel/test_failure_frames.py` that name `substrate.producer.definition`, `substrate.view.definition` or `substrate._support.names`, and the two in `tests/kernel/test_inject_event.py` that name `substrate.producer.definition` or take `RegistrationError` from `substrate.topology.registration`, so each names the module that holds the thing when pass 1 ends: `substrate.producer`, `substrate.view`, `substrate.names`, `substrate.topology.exceptions`. The property to check: neither file contains `substrate._support`, `producer.definition`, `view.definition` or `registration import`, and both still collect and pass the same eight tests.

## prerequisites

- 004 (`ViewName` in `substrate.names`), 010 (`substrate.topology.exceptions`)
- 046 (`View` in `substrate.view`), 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_failure_frames.py` (161 lines)
- `tests/kernel/test_inject_event.py` (140 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change; each file keeps its line count (161 and 140).
- No test is removed, skipped or renamed: each file keeps its four test functions.
- In `test_failure_frames.py`, lines 33 (`substrate.topology.definition`), 32 and 37 (`substrate.termination.policy`) and 38–39 (`substrate.testing_support.assertions`) stay: those modules keep their places.
- In `test_inject_event.py`, lines 24 and 28 (`from substrate.trigger import ...`) and 26 (`substrate.topology.definition`) stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_failure_frames.py`
- `tests/kernel/test_inject_event.py`

### Steps

1. In `tests/kernel/test_failure_frames.py`, change lines 34–36.

   Old lines 34–36:

```python
from substrate.producer.definition import Producer
from substrate.view.definition import View
from substrate._support.names import ViewName
```

   New lines 34–36:

```python
from substrate.producer import Producer
from substrate.view import View
from substrate.names import ViewName
```

2. In `tests/kernel/test_inject_event.py`, change line 27.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

3. In the same file, change line 29.

   Old:

```python
from substrate.topology.registration import RegistrationError
```

   New:

```python
from substrate.topology.exceptions import RegistrationError
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition|view\.definition|registration import' tests/kernel/test_failure_frames.py tests/kernel/test_inject_event.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_failure_frames.py` prints `1`.
- `grep -c '^from substrate.view import View$' tests/kernel/test_failure_frames.py` prints `1`.
- `grep -c '^from substrate.names import ViewName$' tests/kernel/test_failure_frames.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_inject_event.py` prints `1`.
- `grep -c '^from substrate.topology.exceptions import RegistrationError$' tests/kernel/test_inject_event.py` prints `1`.
- `test "$(wc -l < tests/kernel/test_failure_frames.py)" -eq 161 && test "$(wc -l < tests/kernel/test_inject_event.py)" -eq 140` returns 0.
- `grep -cE '^(async )?def test_' tests/kernel/test_failure_frames.py` prints `4`; the same for `tests/kernel/test_inject_event.py` prints `4`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_failure_frames.py tests/kernel/test_inject_event.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_failure_frames.py tests/kernel/test_inject_event.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_failure_frames.py tests/kernel/test_inject_event.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_failure_frames.py tests/kernel/test_inject_event.py -q` reports `8 passed`. The three frame pins of `test_failure_frames.py` compare against the committed fixtures under `tests/fixtures/characterization/`, which do not change.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support`, `producer.definition`, `view.definition` or `topology.registration`, both pass their eight tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. `test_inject_event.py` is one of the four files "Chunk 1c corrections" left to chunk 1d for `RegistrationError`.
- The docstrings of both files cite a sprint, a stage or a phase; they are tests, outside the pass's docstring concern for `src/substrate`, and this card changes import lines only.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
