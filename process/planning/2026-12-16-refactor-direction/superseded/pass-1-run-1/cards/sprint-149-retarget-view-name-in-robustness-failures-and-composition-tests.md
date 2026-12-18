# Sprint 149 — the robustness-failures and composition tests take `ViewName` from `substrate.view`

```yaml
---
id: 149
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `76feb96b`, whose `tests/` is that of `2f3fb7fc`, as card 087 leaves `tests/kernel/test_robustness_failures.py` and card 092 leaves `tests/library/test_composition.py`.

## scope

Change the one import of `ViewName` in `tests/kernel/test_robustness_failures.py` and in `tests/library/test_composition.py` from `substrate.names` to `substrate.view`. The property to check: neither file imports `ViewName` from `names`, and both still collect and pass the same tests.

## prerequisites

- 087 (`test_robustness_failures.py` reads `from substrate.names import ViewName` at line 6)
- 092 (`test_composition.py` reads `from substrate.names import ViewName` at line 22)
- 142 (`substrate.view` exports `ViewName`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_robustness_failures.py` (96 lines)
- `tests/library/test_composition.py` (393 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the two import lines below change; each file keeps its line count (96 and 393).
- No test is removed, skipped or renamed: `test_robustness_failures.py` keeps its seven test functions, `test_composition.py` its sixteen.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_robustness_failures.py`
- `tests/library/test_composition.py`

### Steps

1. In `tests/kernel/test_robustness_failures.py`, change line 6, the first import after `import pytest`. Line 7, `from substrate.event import Subscription`, stays.

   Old:

```python
from substrate.names import ViewName
```

   New:

```python
from substrate.view import ViewName
```

2. In `tests/library/test_composition.py`, change line 22, the last module-level import line, with the same old and new line. Line 21, `from substrate.view import View`, stays.

3. `uv run --locked --extra dev --python 3.12 ruff format tests/kernel/test_robustness_failures.py tests/library/test_composition.py`.

### Content assertions

- `grep -c '^from substrate.view import ViewName$' tests/kernel/test_robustness_failures.py` prints `1`.
- `grep -c '^from substrate.view import ViewName$' tests/library/test_composition.py` prints `1`.
- `sh -c "! grep -q 'names import ViewName' tests/kernel/test_robustness_failures.py tests/library/test_composition.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.view as v, tests.kernel.test_robustness_failures as r, tests.library.test_composition as c; assert r.ViewName is v.ViewName and c.ViewName is v.ViewName"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_robustness_failures.py tests/library/test_composition.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_robustness_failures.py tests/library/test_composition.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_robustness_failures.py tests/library/test_composition.py -q`

No `mypy` command: neither file is under `src/substrate` (deck, "Edited under direction 25").

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both test files import `ViewName` from the View module, and every command above returns 0.

## notes

- Gap C of the review; the `ViewName` chain (142–152).
- Cards 087 and 092 change import lines one for one, so the line numbers above are those at `2f3fb7fc`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
