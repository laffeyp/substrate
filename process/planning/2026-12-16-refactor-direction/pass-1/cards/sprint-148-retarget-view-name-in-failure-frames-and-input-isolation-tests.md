# Sprint 148 — the failure-frames and input-isolation tests take `ViewName` from `substrate.view`

```yaml
---
id: 148
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `76feb96b`, whose `tests/` is that of `2f3fb7fc`, as card 082 leaves `tests/kernel/test_failure_frames.py` and card 083 leaves `tests/kernel/test_input_isolation.py`.

## scope

Change the one import of `ViewName` in `tests/kernel/test_failure_frames.py` and in `tests/kernel/test_input_isolation.py` from `substrate.names` to `substrate.view`. The property to check: neither file imports `ViewName` from `names`, and both still collect and pass the same tests.

## prerequisites

- 082 (`test_failure_frames.py` reads `from substrate.names import ViewName` at line 36)
- 083 (`test_input_isolation.py` reads `from substrate.names import ViewName` at line 26)
- 142 (`substrate.view` exports `ViewName`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_failure_frames.py` (161 lines)
- `tests/kernel/test_input_isolation.py` (151 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the two import lines below change; each file keeps its line count (161 and 151).
- No test is removed, skipped or renamed: `test_failure_frames.py` keeps its four test functions, `test_input_isolation.py` its four.
- The frame fixtures under `tests/fixtures/characterization/` do not change.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_failure_frames.py`
- `tests/kernel/test_input_isolation.py`

### Steps

1. In `tests/kernel/test_failure_frames.py`, change line 36. Line 35, `from substrate.view import View`, and line 37 stay.

   Old:

```python
from substrate.names import ViewName
```

   New:

```python
from substrate.view import ViewName
```

2. In `tests/kernel/test_input_isolation.py`, change line 26, the last import line, with the same old and new line. Line 25, `from substrate.view import View`, stays.

3. `uv run --locked --extra dev --python 3.12 ruff format tests/kernel/test_failure_frames.py tests/kernel/test_input_isolation.py`.

### Content assertions

- `grep -c '^from substrate.view import ViewName$' tests/kernel/test_failure_frames.py` prints `1`.
- `grep -c '^from substrate.view import ViewName$' tests/kernel/test_input_isolation.py` prints `1`.
- `sh -c "! grep -q 'names import ViewName' tests/kernel/test_failure_frames.py tests/kernel/test_input_isolation.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.view as v, tests.kernel.test_failure_frames as f, tests.kernel.test_input_isolation as i; assert f.ViewName is v.ViewName and i.ViewName is v.ViewName"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_failure_frames.py tests/kernel/test_input_isolation.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_failure_frames.py tests/kernel/test_input_isolation.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_failure_frames.py tests/kernel/test_input_isolation.py -q`

No `mypy` command: neither file is under `src/substrate` (deck, "Edited under direction 25").

## observation contract

- No record changes by design. The three frame pins of `test_failure_frames.py` compare against the committed fixtures, which do not change. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both test files import `ViewName` from the View module, and every command above returns 0.

## notes

- Gap C of the review; the `ViewName` chain (142–152).
- Cards 082 and 083 change import lines one for one, so the line numbers above are those at `2f3fb7fc`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
