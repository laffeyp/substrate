# Sprint 569 — retarget the grader and repair instruments to language_models

```yaml
---
id: 569
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +33 (cross-package: examples). Written against substrate `fbddbee4` as cards 369–391 leave it; no earlier card changes either file (card 236 reads them only).

## scope

Change the `substrate.models.model_call` import of `src/substrate/examples/conversation/instruments/grader.py` and `src/substrate/examples/conversation/instruments/repair.py` to `substrate.language_models.model_call`. The property to check: neither file names `substrate.models`, and the conversation tests pass.

## prerequisites

- 391 (and through it 375: `substrate.language_models.model_call`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/conversation/instruments/grader.py` (65 lines)
- `src/substrate/examples/conversation/instruments/repair.py` (45 lines)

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

- `src/substrate/examples/conversation/instruments/grader.py`
- `src/substrate/examples/conversation/instruments/repair.py`

### Steps

1. In `src/substrate/examples/conversation/instruments/grader.py`, replace line 23.

   Old:

```python
from substrate.models.model_call import Responder, ModelRequest
```

   New:

```python
from substrate.language_models.model_call import Responder, ModelRequest
```

2. In `src/substrate/examples/conversation/instruments/repair.py`, replace line 20.

   Old:

```python
from substrate.models.model_call import Responder, ModelRequest
```

   New:

```python
from substrate.language_models.model_call import Responder, ModelRequest
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/examples/conversation/instruments/grader.py src/substrate/examples/conversation/instruments/repair.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' src/substrate/examples/conversation/instruments/grader.py src/substrate/examples/conversation/instruments/repair.py"` returns 0.
- `grep -c '^from substrate\.language_models\.model_call import Responder, ModelRequest$' src/substrate/examples/conversation/instruments/grader.py` prints `1`.
- `grep -c '^from substrate\.language_models\.model_call import Responder, ModelRequest$' src/substrate/examples/conversation/instruments/repair.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/conversation/instruments/grader.py src/substrate/examples/conversation/instruments/repair.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/conversation/instruments/grader.py src/substrate/examples/conversation/instruments/repair.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/conversation/instruments/grader.py src/substrate/examples/conversation/instruments/repair.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/conversation -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both instruments import from `substrate.language_models.model_call`, and every command above returns 0.

## notes

- Inventory instance M1 (importers), I-7; deck section "Cross-package", examples.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
