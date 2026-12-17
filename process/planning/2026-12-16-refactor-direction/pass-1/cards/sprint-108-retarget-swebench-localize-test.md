# Sprint 108 — `research/tests/swebench/solver/test_swebench_localize.py` imports from the new place

```yaml
---
id: 108
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes the file.

## scope

Change the one import in `research/tests/swebench/solver/test_swebench_localize.py` that names `substrate.producer.definition`, so it names `substrate.producer`. The property to check: the file does not contain `producer.definition`, and it still collects and passes the same four tests. This is the last of the 109 importers outside the chunk; after it, no file under `tests`, `research` or `scripts` names an old chunk-1 path as an import.

## prerequisites

- 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053. Cards 054–107 move the other 108 importers; the last content assertion below holds only once all of them have run.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/solver/test_swebench_localize.py` (68 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import line below changes; the file keeps its 68 lines.
- No test is removed, skipped or renamed: the file keeps its four test functions.
- Lines 7–11 and 13–21 stay; none of the modules they name moves in chunk 1.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/solver/test_swebench_localize.py`

### Steps

1. In `research/tests/swebench/solver/test_swebench_localize.py`, change line 12.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition' research/tests/swebench/solver/test_swebench_localize.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' research/tests/swebench/solver/test_swebench_localize.py` prints `1`.
- `test "$(wc -l < research/tests/swebench/solver/test_swebench_localize.py)" -eq 68` returns 0.
- `grep -cE '^(async )?def test_' research/tests/swebench/solver/test_swebench_localize.py` prints `4`.
- Once cards 054–108 have all run: `sh -c "! git grep -nE '^ *(from|import) (substrate\._support|substrate\.(predicate\.definition|producer\.(definition|embedded|failure)|view\.(definition|standard)|trigger\.(context|definition)))' -- tests research scripts"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/solver/test_swebench_localize.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/solver/test_swebench_localize.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/solver/test_swebench_localize.py -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`

No `mypy` command: the changed file is under `research/tests/`, and `mypy` checks `src/substrate` only. The `--collect-only` command runs no test; it imports every test module and is the end-of-range check for 054–108.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/solver/test_swebench_localize.py -q` reports `4 passed`. The localizer runs with `DeterministicResponder`; no network or model is used.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The file names `substrate.producer`, it passes its four tests, no test or script file imports an old chunk-1 path, and every command above returns 0.

## notes

- One of the 109 importers outside the chunk; the deck's row gives this card one file.
- The last content assertion is the end-of-range check for 054–108. It searches import lines only, at any indent, because three test files hold string text that the cards changed as well (093, 094) and `tests/kernel/test_typed_topology.py` keeps module names in strings until card 121. The remove cards 115, 116, 118–120 and 122–124 run their own wider searches.
- `--collect-only` over `tests` and `research/tests` imports every test module, so an importer the cards missed would fail it.
- `mypy` checks `src/substrate` only, so this file is covered by `ruff` and by its own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
