# Sprint 092 — the imports of `tests/kernel/test_typed_topology.py`, and `tests/library/test_composition.py`, name the new places

```yaml
---
id: 092
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the two module-level imports of `tests/kernel/test_typed_topology.py` that name `substrate.producer.definition` or `substrate.view.standard`, and the six imports of `tests/library/test_composition.py` that name `substrate.producer.embedded` (three, two of them inside test functions), `substrate.producer.definition`, `substrate.view.definition` or `substrate._support.names`, so each names the module that holds the thing when pass 1 ends: `substrate.producer`, `substrate.view`, `substrate.embedded`, `substrate.names`. The strings inside `test_trigger_import_orders_and_exports` are not touched here; card 121 changes them. The property to check: no import line of either file names `substrate._support`, `producer.definition`, `producer.embedded`, `view.definition` or `view.standard`, and both files still collect and pass the same 31 tests.

## prerequisites

- 004 (`ViewName` in `substrate.names`)
- 046 (`View`), 047 (`kind_buffer` in `substrate.view`), 049 (`Embedded`, `EmbeddedSubstrate`, `EmbeddedInput`, `InnerRootRequired`, `_inner_root_from_input` in `substrate.embedded`), 051 (`Producer` in `substrate.producer`)
- 074 (`tests/support/typed_ensemble.py`, which `test_typed_topology.py` imports, already takes the parts from the packages) and 076 (`tests/kernel/typed_topology_negatives.py`, which `test_four_wiring_mistakes_rejected_by_mypy` checks); this card needs nothing from either
- Deck order: this card runs after 053. Card 116, which removes `producer/embedded.py`, names this card as a prerequisite; card 121 changes `test_typed_topology.py` after it.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_typed_topology.py` (290 lines)
- `tests/library/test_composition.py` (393 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change; each file keeps its line count (290 and 393).
- In `test_typed_topology.py`, lines 36–114 are not touched: the four module names in the parametrize list (lines 52–55) and the script of `test_trigger_import_orders_and_exports` (lines 61–107) are card 121's. Lines 27–31, 33–34 and 36–44 stay.
- No test is removed, skipped or renamed: `test_typed_topology.py` keeps its eight test functions (one parametrized eight ways), `test_composition.py` its sixteen.
- In `test_composition.py`, lines 14–18 and 20 stay, and the function-local `from substrate.conformance.run_checks import BASIC, CountReached` (line 332) stays.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_typed_topology.py`
- `tests/library/test_composition.py`

### Steps

1. In `tests/kernel/test_typed_topology.py`, change line 32.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

2. In the same file, change line 35.

   Old:

```python
from substrate.view.standard import kind_buffer
```

   New:

```python
from substrate.view import kind_buffer
```

3. In `tests/library/test_composition.py`, change line 13.

   Old:

```python
from substrate.producer.embedded import Embedded, EmbeddedSubstrate
```

   New:

```python
from substrate.embedded import Embedded, EmbeddedSubstrate
```

4. In the same file, change line 19.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

5. In the same file, change lines 21–22.

   Old:

```python
from substrate.view.definition import View
from substrate._support.names import ViewName
```

   New:

```python
from substrate.view import View
from substrate.names import ViewName
```

6. In the same file, change line 363, inside `test_embedded_input_records_the_same_resolved_input_as_the_dict`. It is indented four spaces.

   Old:

```python
    from substrate.producer.embedded import EmbeddedInput
```

   New:

```python
    from substrate.embedded import EmbeddedInput
```

7. In the same file, change line 383, inside `test_inner_root_from_input_reads_the_typed_field_and_refuses_when_absent`: the first line of a parenthesised import of three names (`EmbeddedInput`, `InnerRootRequired`, `_inner_root_from_input`, lines 384–386) that closes with `    )` at line 387. Lines 384–387 stay. It is indented four spaces.

   Old:

```python
    from substrate.producer.embedded import (
```

   New:

```python
    from substrate.embedded import (
```

### Content assertions

- `sh -c "! grep -qE '^ *(from|import) substrate(\._support|\.producer\.definition|\.producer\.embedded|\.view\.definition|\.view\.standard)' tests/kernel/test_typed_topology.py tests/library/test_composition.py"` returns 0.
- `sh -c "! grep -qE 'substrate\._support|producer\.(definition|embedded)|view\.(definition|standard)' tests/library/test_composition.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_typed_topology.py` prints `1`.
- `grep -c '^from substrate.view import kind_buffer$' tests/kernel/test_typed_topology.py` prints `1`.
- `grep -c '"substrate.predicate.definition",' tests/kernel/test_typed_topology.py` prints `1` (the parametrize list is left for card 121).
- `grep -c '^from substrate.embedded import Embedded, EmbeddedSubstrate$' tests/library/test_composition.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/library/test_composition.py` prints `1`.
- `grep -c '^from substrate.view import View$' tests/library/test_composition.py` prints `1`.
- `grep -c '^from substrate.names import ViewName$' tests/library/test_composition.py` prints `1`.
- `grep -c '^    from substrate.embedded import EmbeddedInput$' tests/library/test_composition.py` prints `1`.
- `grep -c '^    from substrate.embedded import ($' tests/library/test_composition.py` prints `1`.
- `test "$(wc -l < tests/kernel/test_typed_topology.py)" -eq 290 && test "$(wc -l < tests/library/test_composition.py)" -eq 393` returns 0.
- `grep -cE '^(async )?def test_' tests/kernel/test_typed_topology.py` prints `8`; the same for `tests/library/test_composition.py` prints `16`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_typed_topology.py tests/library/test_composition.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_typed_topology.py tests/library/test_composition.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py tests/library/test_composition.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py tests/library/test_composition.py -q` reports `31 passed`: fifteen in `test_typed_topology.py` (eight import-order cases and seven tests) and sixteen in `test_composition.py`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

No import line of either file names an old chunk-1 path, `test_composition.py` takes every embedded-run name from `substrate.embedded`, both files pass their 31 tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. The deck's row for this card: "`tests/kernel/test_typed_topology.py` (its imports only; its layout assertions are card 121)". `test_composition.py` is the second of the two importers of `substrate.producer.embedded` "Chunk 1c corrections" left to chunk 1d (091 moves the first).
- `test_composition.py` reads the private `_inner_root_from_input` (search B4 of chunk 1b); `substrate.embedded` holds it from card 049 on, as "Chunk 1b corrections" (what chunks 1c and 1d need) states. `InnerRootRequired` is defined in `substrate.exceptions` (card 012) and imported back by `substrate.embedded` under its own name, so the three names stay one import.
- `test_four_wiring_mistakes_rejected_by_mypy` runs `mypy --strict` over `tests/kernel/typed_topology_negatives.py`, which card 076 retargets; the four messages it looks for name `Ctx[Candidate]`, `Wrong` and `Adjudicate`, none of which is a module path.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
