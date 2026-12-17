# Sprint 147 — the pipeline reference and the robustness topologies take `ViewName` from `substrate.view`

```yaml
---
id: 147
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `76feb96b`, whose `src/` and `tests/` are those of `2f3fb7fc`, as card 072 leaves `src/substrate/examples/spec_references/pipeline.py` and card 075 leaves `tests/kernel/robustness_topologies.py`.

## scope

Change the import of `ViewName` in `src/substrate/examples/spec_references/pipeline.py` and in `tests/kernel/robustness_topologies.py` from `substrate.names` to `substrate.view`. In `pipeline.py` the line imports `kebab` too, which stays in `substrate.names`, so it splits into two lines. The property to check: neither file imports `ViewName` from `names`, `pipeline.py` still takes `kebab` from `substrate.names`, and the `ViewName` each module holds is `substrate.view.ViewName`.

## prerequisites

- 072 (`pipeline.py` reads `from substrate.names import ViewName, kebab` at line 52)
- 075 (`robustness_topologies.py` reads `from substrate.names import ViewName` at line 8)
- 142 (`substrate.view` exports `ViewName`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/spec_references/pipeline.py` (272 lines)
- `tests/kernel/robustness_topologies.py` (302 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change. `pipeline.py` goes from 272 to 273 lines; `robustness_topologies.py` stays at 302.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/spec_references/pipeline.py`
- `tests/kernel/robustness_topologies.py`

### Steps

1. In `src/substrate/examples/spec_references/pipeline.py`, replace line 52 with two lines. Line 53, `from substrate.producer import Producer`, stays.

   Old:

```python
from substrate.names import ViewName, kebab
```

   New:

```python
from substrate.names import kebab
from substrate.view import ViewName
```

2. In `tests/kernel/robustness_topologies.py`, change line 8. Line 7, `from substrate.limits import BLOB_THRESHOLD_BYTES`, and line 9 stay.

   Old:

```python
from substrate.names import ViewName
```

   New:

```python
from substrate.view import ViewName
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/examples/spec_references/pipeline.py tests/kernel/robustness_topologies.py`.

### Content assertions

- `grep -c '^from substrate.names import kebab$' src/substrate/examples/spec_references/pipeline.py` prints `1`.
- `grep -c '^from substrate.view import ViewName$' src/substrate/examples/spec_references/pipeline.py` prints `1`.
- `grep -c '^from substrate.view import ViewName$' tests/kernel/robustness_topologies.py` prints `1`.
- `sh -c "! grep -q 'names import ViewName' src/substrate/examples/spec_references/pipeline.py tests/kernel/robustness_topologies.py"` returns 0.
- `test "$(wc -l < src/substrate/examples/spec_references/pipeline.py)" -eq 273` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.view as v, substrate.names as n, substrate.examples.spec_references.pipeline as p, tests.kernel.robustness_topologies as r; assert p.ViewName is v.ViewName and r.ViewName is v.ViewName and p.kebab is n.kebab"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/spec_references/pipeline.py tests/kernel/robustness_topologies.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/spec_references/pipeline.py tests/kernel/robustness_topologies.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/spec_references/pipeline.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/spec_references/test_reference_topologies.py tests/examples/test_golden_master.py tests/examples/test_examples_are_declarations.py tests/kernel/test_robustness_failures.py tests/kernel/test_robustness_ingestion.py tests/kernel/test_robustness_storage_and_cooldown.py -q`

`mypy` runs on the source file only: `[tool.mypy] files = ["src/substrate"]`, and test files are not held to strict mode (deck, "Edited under direction 25").

## observation contract

- No record changes by design: the View names `invalid-by-row` and `boom` are built by the same calls. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files import `ViewName` from the View module, `pipeline.py` keeps `kebab` from `substrate.names`, and every command above returns 0.

## notes

- Gap C of the review; the `ViewName` chain (142–152). The tests are those cards 072 and 075 run that cover these two files; the three `test_robustness_*` files import `robustness_topologies.py`.
- Cards 072 and 075 change import lines one for one, so the line numbers above are those at `2f3fb7fc`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
