# Sprint 566 — retarget the adversarial-pair and best-of-n-verified examples to language_models

```yaml
---
id: 566
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +30 (cross-package: examples). Written against substrate `fbddbee4` as cards 269 and 369–391 leave it. Card 269 replaces `adversarial_pair.py` lines 3–24 with one line, so every later line of that file sits 21 lines higher than at `fbddbee4`; the line numbers below are the ones after 269. No earlier card changes `best_of_n_verified.py` (cards 231 and 403 name it as context only).

## scope

Change the `substrate.models.` imports of `src/substrate/examples/adversarial_pair.py` and `src/substrate/examples/best_of_n_verified.py` to `substrate.language_models.`. The property to check: neither file names `substrate.models`, and the adversarial-pair and installed-examples tests pass.

## prerequisites

- 269 (the docstring of `adversarial_pair.py`; this card's line numbers follow it)
- 391 (and through it 375, 377, 385)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/adversarial_pair.py` (148 lines, as card 269 leaves it)
- `src/substrate/examples/best_of_n_verified.py` (137 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only import lines change, two of them inside `adversarial_pair_topology`; the run records the examples produce are unchanged, since each name is one object at both paths (cards 375, 377, 385).
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/adversarial_pair.py`
- `src/substrate/examples/best_of_n_verified.py`

### Steps

1. In `src/substrate/examples/adversarial_pair.py`, replace line 15 (line 36 at `fbddbee4`).

   Old:

```python
from substrate.models.model_call import Responder, ModelRequest
```

   New:

```python
from substrate.language_models.model_call import Responder, ModelRequest
```

2. In the same file, replace lines 93–94 (114–115 at `fbddbee4`; four spaces of indent, inside `adversarial_pair_topology`).

   Old:

```python
    from substrate.models.deterministic_responder import DeterministicResponder
    from substrate.models.ollama.responder import OllamaResponder
```

   New:

```python
    from substrate.language_models.deterministic_responder import DeterministicResponder
    from substrate.language_models.ollama.responder import OllamaResponder
```

3. In `src/substrate/examples/best_of_n_verified.py`, replace line 12.

   Old:

```python
from substrate.models.model_call import ModelRequest, ModelUsage, Responder
```

   New:

```python
from substrate.language_models.model_call import ModelRequest, ModelUsage, Responder
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/examples/adversarial_pair.py src/substrate/examples/best_of_n_verified.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' src/substrate/examples/adversarial_pair.py src/substrate/examples/best_of_n_verified.py"` returns 0.
- `grep -c 'from substrate\.language_models\.' src/substrate/examples/adversarial_pair.py` prints `3`.
- `grep -c '^from substrate\.language_models\.model_call import ModelRequest, ModelUsage, Responder$' src/substrate/examples/best_of_n_verified.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/adversarial_pair.py src/substrate/examples/best_of_n_verified.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/adversarial_pair.py src/substrate/examples/best_of_n_verified.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/adversarial_pair.py src/substrate/examples/best_of_n_verified.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_adversarial_pair.py tests/test_installed_public_examples.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both examples import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers), I-7; deck section "Cross-package", examples.
- `tests/examples/test_real_model_demos.py` also imports `adversarial_pair`; it calls a live Ollama model when one is present and is left to chunk close, as the examples deck leaves it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
