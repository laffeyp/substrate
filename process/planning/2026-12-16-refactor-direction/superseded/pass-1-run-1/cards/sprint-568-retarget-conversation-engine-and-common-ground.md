# Sprint 568 — retarget the conversation engine and the common-ground instrument to language_models

```yaml
---
id: 568
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +32 (cross-package: examples). Written against substrate `fbddbee4` as cards 239 and 369–391 leave it. Card 239 replaces `conversation/engine.py` lines 3–31 with one line, so every later line of that file sits 28 lines higher; the line numbers below are the ones after 239. No earlier card changes `conversation/instruments/common_ground.py` (card 236 reads it only).

## scope

Change the `substrate.models.` imports of `src/substrate/examples/conversation/engine.py` and `src/substrate/examples/conversation/instruments/common_ground.py` to `substrate.language_models.`. The property to check: neither file names `substrate.models`, and the conversation tests pass.

## prerequisites

- 239 (the docstring of `engine.py`; this card's line numbers follow it)
- 391 (and through it 375, 377, 385)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/conversation/engine.py` (207 lines, as card 239 leaves it)
- `src/substrate/examples/conversation/instruments/common_ground.py` (42 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only import lines change; the conversation records are unchanged, since each name is one object at both paths.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/conversation/engine.py`
- `src/substrate/examples/conversation/instruments/common_ground.py`

### Steps

1. In `src/substrate/examples/conversation/engine.py`, replace lines 19–21 (47–49 at `fbddbee4`).

   Old:

```python
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.ollama.responder import OllamaResponder
from substrate.models.model_call import Responder, ModelRequest
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
from substrate.language_models.ollama.responder import OllamaResponder
from substrate.language_models.model_call import Responder, ModelRequest
```

2. In `src/substrate/examples/conversation/instruments/common_ground.py`, replace line 22.

   Old:

```python
from substrate.models.model_call import Responder, ModelRequest
```

   New:

```python
from substrate.language_models.model_call import Responder, ModelRequest
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/examples/conversation/engine.py src/substrate/examples/conversation/instruments/common_ground.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' src/substrate/examples/conversation/engine.py src/substrate/examples/conversation/instruments/common_ground.py"` returns 0.
- `grep -c '^from substrate\.language_models\.' src/substrate/examples/conversation/engine.py` prints `3`.
- `grep -c '^from substrate\.language_models\.model_call import Responder, ModelRequest$' src/substrate/examples/conversation/instruments/common_ground.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/conversation/engine.py src/substrate/examples/conversation/instruments/common_ground.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/conversation/engine.py src/substrate/examples/conversation/instruments/common_ground.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/conversation/engine.py src/substrate/examples/conversation/instruments/common_ground.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/conversation -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both modules import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers), I-7; deck section "Cross-package", examples.
- No test names `common_ground` directly; `tests/examples/conversation` runs `natural_conversation`, which builds the instrument.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
