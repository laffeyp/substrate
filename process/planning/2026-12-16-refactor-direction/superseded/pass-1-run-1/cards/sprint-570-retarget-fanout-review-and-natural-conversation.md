# Sprint 570 — retarget the fanout-review and natural-conversation examples to language_models

```yaml
---
id: 570
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +34 (cross-package: examples). Written against substrate `fbddbee4` as cards 369–391 leave it; no earlier card changes either file (cards 232 and 403 name `fanout_review.py` as context only).

## scope

Change the `substrate.models.` imports of `src/substrate/examples/fanout_review.py` and `src/substrate/examples/natural_conversation.py` to `substrate.language_models.`. The property to check: neither file names `substrate.models`, and the conversation and installed-examples tests pass.

## prerequisites

- 391 (and through it 375 and 377)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/fanout_review.py` (104 lines)
- `src/substrate/examples/natural_conversation.py` (100 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only import lines change; the `natural_conversation` records are unchanged, since each name is one object at both paths.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/fanout_review.py`
- `src/substrate/examples/natural_conversation.py`

### Steps

1. In `src/substrate/examples/fanout_review.py`, replace line 15.

   Old:

```python
from substrate.models.model_call import Responder
```

   New:

```python
from substrate.language_models.model_call import Responder
```

2. In `src/substrate/examples/natural_conversation.py`, replace lines 19–20.

   Old:

```python
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import Responder
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
from substrate.language_models.model_call import Responder
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/examples/fanout_review.py src/substrate/examples/natural_conversation.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' src/substrate/examples/fanout_review.py src/substrate/examples/natural_conversation.py"` returns 0.
- `grep -c '^from substrate\.language_models\.' src/substrate/examples/natural_conversation.py` prints `2`.
- `grep -c '^from substrate\.language_models\.model_call import Responder$' src/substrate/examples/fanout_review.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/fanout_review.py src/substrate/examples/natural_conversation.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/fanout_review.py src/substrate/examples/natural_conversation.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/fanout_review.py src/substrate/examples/natural_conversation.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/conversation tests/test_installed_public_examples.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both examples import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers), I-7; deck section "Cross-package", examples.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
