# Sprint 144 — the best-of-N and code-review topologies take `ViewName` from `substrate.view`

```yaml
---
id: 144
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `76feb96b`, whose `src/` is that of `2f3fb7fc`, as card 066 leaves both files.

## scope

Change the one import of `ViewName` in `src/substrate/topologies/best_of_n/__init__.py` and in `src/substrate/topologies/code_review/__init__.py` from `substrate.names` to `substrate.view`. The property to check: neither file imports `ViewName` from `names`, and the `ViewName` each module holds is `substrate.view.ViewName`.

## prerequisites

- 066 (both files read `from ...names import ViewName`)
- 142 (`substrate.view` exports `ViewName`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topologies/best_of_n/__init__.py` (185 lines)
- `src/substrate/topologies/code_review/__init__.py` (175 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the two import lines below change; `best_of_n.__all__` is not touched.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/best_of_n/__init__.py`
- `src/substrate/topologies/code_review/__init__.py`

### Steps

1. In `src/substrate/topologies/best_of_n/__init__.py`, change line 43. Line 42, `from ...view import View`, stays.

   Old:

```python
from ...names import ViewName
```

   New:

```python
from ...view import ViewName
```

2. In `src/substrate/topologies/code_review/__init__.py`, change line 40 with the same old and new line. Line 39, `from ...view import View`, and line 41, `from ...predicate import completed`, stay.

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py`.

### Content assertions

- `grep -c '^from ...view import ViewName$' src/substrate/topologies/best_of_n/__init__.py` prints `1`.
- `grep -c '^from ...view import ViewName$' src/substrate/topologies/code_review/__init__.py` prints `1`.
- `sh -c "! grep -q 'names import ViewName' src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.view as v, substrate.topologies.best_of_n as b, substrate.topologies.code_review as c; assert b.ViewName is v.ViewName and c.ViewName is v.ViewName; assert b.VERDICTS.name == 'verdicts' and c.CRITIQUES.name == 'critiques'"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_best_of_n_fragment.py tests/agents/patterns/test_best_of_n_join.py tests/agents/patterns/test_code_review.py tests/agents/patterns/test_code_review_declared.py tests/agents/patterns/test_code_review_join.py tests/agents/patterns/test_code_review_golden_master.py -q`

## observation contract

- No record changes by design: the View names `verdicts` and `critiques` are built by the same calls; `test_code_review_golden_master.py` compares a fresh run with the committed record. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both topologies import `ViewName` from the View module, and every command above returns 0.

## notes

- Gap C of the review; the `ViewName` chain (142–152). The tests are those card 066 runs for these files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
