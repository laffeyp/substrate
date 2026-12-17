# Sprint 146 — pair coding and the codesynth reference take `ViewName` from `substrate.view`

```yaml
---
id: 146
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `76feb96b`, whose `src/` is that of `2f3fb7fc`, as card 070 leaves `src/substrate/examples/pair_coding.py` and card 071 leaves `src/substrate/examples/spec_references/codesynth.py`.

## scope

Change the one import of `ViewName` in `src/substrate/examples/pair_coding.py` and in `src/substrate/examples/spec_references/codesynth.py` from `substrate.names` to `substrate.view`. The property to check: neither file imports `ViewName` from `names`, and the `ViewName` each module holds is `substrate.view.ViewName`.

## prerequisites

- 070 (`pair_coding.py` reads `from substrate.names import ViewName` at line 56)
- 071 (`codesynth.py` reads `from substrate.names import ViewName` at line 48)
- 142 (`substrate.view` exports `ViewName`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/pair_coding.py` (181 lines)
- `src/substrate/examples/spec_references/codesynth.py` (196 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the two import lines below change; each file keeps its line count (181 and 196).
- `codesynth.py` keeps `import ast` and the inner function named `ast`.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/pair_coding.py`
- `src/substrate/examples/spec_references/codesynth.py`

### Steps

1. In `src/substrate/examples/pair_coding.py`, change line 56, the last import line. Line 55, `from substrate.view import View`, stays.

   Old:

```python
from substrate.names import ViewName
```

   New:

```python
from substrate.view import ViewName
```

2. In `src/substrate/examples/spec_references/codesynth.py`, change line 48 with the same old and new line. Line 47, `from substrate.view import View`, and line 49, `from substrate.embedded import Embedded, EmbeddedInput`, stay.

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/examples/pair_coding.py src/substrate/examples/spec_references/codesynth.py`.

### Content assertions

- `grep -c '^from substrate.view import ViewName$' src/substrate/examples/pair_coding.py` prints `1`.
- `grep -c '^from substrate.view import ViewName$' src/substrate/examples/spec_references/codesynth.py` prints `1`.
- `sh -c "! grep -q 'names import ViewName' src/substrate/examples/pair_coding.py src/substrate/examples/spec_references/codesynth.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.view as v, substrate.examples.pair_coding as p, substrate.examples.spec_references.codesynth as c; assert p.ViewName is v.ViewName and c.ViewName is v.ViewName; assert p.CODE.name == 'code'"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/pair_coding.py src/substrate/examples/spec_references/codesynth.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/pair_coding.py src/substrate/examples/spec_references/codesynth.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/pair_coding.py src/substrate/examples/spec_references/codesynth.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_pair_coding.py tests/examples/spec_references/test_reference_topologies.py tests/examples/test_golden_master.py tests/examples/test_examples_are_declarations.py -q`

## observation contract

- No record changes by design: the View names `code` and `buffer-write` are built by the same calls; `test_golden_master.py` compares fresh runs with the committed records. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both examples import `ViewName` from the View module, and every command above returns 0.

## notes

- Gap C of the review; the `ViewName` chain (142–152). The tests are those cards 070 and 071 run that cover these two files.
- Cards 070 and 071 change import lines one for one, so the line numbers above are those at `2f3fb7fc`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
