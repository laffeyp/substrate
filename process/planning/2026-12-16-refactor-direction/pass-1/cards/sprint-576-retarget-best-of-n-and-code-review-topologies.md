# Sprint 576 — retarget the best-of-n and code-review topologies to language_models

```yaml
---
id: 576
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +40 (cross-package: topologies). Written against substrate `fbddbee4` as cards 399, 402, 403, 405 and 369–391 leave it. Card 399 replaces `best_of_n/__init__.py` lines 3–27 with one line (every later line 24 higher); card 402 replaces `code_review/__init__.py` lines 3–20 with one line (every later line 17 higher). Cards 403 and 405 change lines below the line this card changes in each file, so its number is the one after 399 and 402.

## scope

Change the relative `...models.model_call` import of `src/substrate/topologies/best_of_n/__init__.py` and `src/substrate/topologies/code_review/__init__.py` to `...language_models.model_call`. The property to check: neither file names `models.model_call`, and the best-of-n and code-review tests pass.

## prerequisites

- 399, 403 (both change `best_of_n/__init__.py`)
- 402, 403, 405 (all change `code_review/__init__.py`)
- 391 (and through it 375: `substrate.language_models.model_call`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topologies/best_of_n/__init__.py` (as cards 399 and 403 leave it)
- `src/substrate/topologies/code_review/__init__.py` (as cards 402, 403 and 405 leave it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only one import line in each file changes; `ModelUsage`, `Responder` and `ModelRequest` are one object at both paths (card 375), so the records the topologies write are unchanged.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/best_of_n/__init__.py`
- `src/substrate/topologies/code_review/__init__.py`

### Steps

1. In `src/substrate/topologies/best_of_n/__init__.py`, replace line 13 (line 37 at `fbddbee4`).

   Old:

```python
from ...models.model_call import ModelUsage
```

   New:

```python
from ...language_models.model_call import ModelUsage
```

2. In `src/substrate/topologies/code_review/__init__.py`, replace line 18 (line 35 at `fbddbee4`).

   Old:

```python
from ...models.model_call import Responder, ModelRequest, ModelUsage
```

   New:

```python
from ...language_models.model_call import Responder, ModelRequest, ModelUsage
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py`.

### Content assertions

- `sh -c "! grep -qE '(\.\.\.|substrate\.)models\.' src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py"` returns 0 (the pattern needs `...` or `substrate.` right before `models.`, so `...language_models.` does not match it).
- `grep -c '^from \.\.\.language_models\.model_call import ModelUsage$' src/substrate/topologies/best_of_n/__init__.py` prints `1`.
- `grep -c '^from \.\.\.language_models\.model_call import Responder, ModelRequest, ModelUsage$' src/substrate/topologies/code_review/__init__.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_best_of_n_fragment.py tests/agents/patterns/test_code_review.py tests/agents/patterns/test_code_review_declared.py tests/agents/patterns/test_code_review_golden_master.py -q`

## observation contract

- No record changes by design. `test_code_review_golden_master.py` compares the code-review run with its committed record. The full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both topologies import from `...language_models.model_call`, and every command above returns 0.

## notes

- Inventory instance M1 (importers), I-7; deck section "Cross-package", topologies.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
