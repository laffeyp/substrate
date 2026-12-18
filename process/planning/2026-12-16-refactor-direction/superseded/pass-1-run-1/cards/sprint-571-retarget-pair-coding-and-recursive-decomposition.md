# Sprint 571 — retarget the pair-coding and recursive-decomposition examples to language_models

```yaml
---
id: 571
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +35 (cross-package: examples). Written against substrate `fbddbee4` as cards 275, 277 and 369–391 leave it. Card 275 replaces `pair_coding.py` lines 3–36 with one line (every later line 33 higher); card 277 replaces `recursive_decomposition.py` lines 3–21 with one line (every later line 18 higher). The line numbers below are the ones after those cards.

## scope

Change the `substrate.models.model_call` import of `src/substrate/examples/pair_coding.py` and `src/substrate/examples/recursive_decomposition.py` to `substrate.language_models.model_call`. The property to check: neither file names `substrate.models`, and the two examples' tests pass.

## prerequisites

- 275, 277 (the docstrings of the two files; this card's line numbers follow them)
- 391 (and through it 375: `substrate.language_models.model_call`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/pair_coding.py` (148 lines, as card 275 leaves it)
- `src/substrate/examples/recursive_decomposition.py` (154 lines, as card 277 leaves it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only one import line in each file changes.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/pair_coding.py`
- `src/substrate/examples/recursive_decomposition.py`

### Steps

1. In `src/substrate/examples/pair_coding.py`, replace line 17 (line 50 at `fbddbee4`).

   Old:

```python
from substrate.models.model_call import Responder, ModelRequest
```

   New:

```python
from substrate.language_models.model_call import Responder, ModelRequest
```

2. In `src/substrate/examples/recursive_decomposition.py`, replace line 15 (line 33 at `fbddbee4`).

   Old:

```python
from substrate.models.model_call import Responder, ModelRequest
```

   New:

```python
from substrate.language_models.model_call import Responder, ModelRequest
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/examples/pair_coding.py src/substrate/examples/recursive_decomposition.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' src/substrate/examples/pair_coding.py src/substrate/examples/recursive_decomposition.py"` returns 0.
- `grep -c '^from substrate\.language_models\.model_call import Responder, ModelRequest$' src/substrate/examples/pair_coding.py` prints `1`.
- `grep -c '^from substrate\.language_models\.model_call import Responder, ModelRequest$' src/substrate/examples/recursive_decomposition.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/pair_coding.py src/substrate/examples/recursive_decomposition.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/pair_coding.py src/substrate/examples/recursive_decomposition.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/pair_coding.py src/substrate/examples/recursive_decomposition.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_pair_coding.py tests/examples/test_recursive_decomposition.py tests/examples/test_recursive_decomposition_declared.py tests/examples/test_topology_replay.py -q`

## observation contract

- No record changes by design. `tests/examples/test_topology_replay.py` replays both examples' committed records. The full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both examples import from `substrate.language_models.model_call`, and every command above returns 0.

## notes

- Inventory instance M1 (importers), I-7; deck section "Cross-package", examples.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
