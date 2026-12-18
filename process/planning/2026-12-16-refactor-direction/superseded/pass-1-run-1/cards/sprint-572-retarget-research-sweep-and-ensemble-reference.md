# Sprint 572 — retarget the research-sweep example and the ensemble reference to language_models

```yaml
---
id: 572
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +36 (cross-package: examples). Written against substrate `fbddbee4` as cards 240 and 369–391 leave it. Card 240 replaces `spec_references/ensemble.py` lines 3–26 with one line, so every later line of that file sits 23 lines higher; the line number below is the one after 240. No earlier card changes `research_sweep.py` (card 233 names it as context only).

## scope

Change the `substrate.models.model_call` import of `src/substrate/examples/research_sweep.py` and `src/substrate/examples/spec_references/ensemble.py` to `substrate.language_models.model_call`. The property to check: neither file names `substrate.models`, and the reference-topology and installed-examples tests pass.

## prerequisites

- 240 (the docstring of `ensemble.py`; this card's line number follows it)
- 391 (and through it 375: `substrate.language_models.model_call`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/research_sweep.py` (227 lines)
- `src/substrate/examples/spec_references/ensemble.py` (107 lines, as card 240 leaves it)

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

- `src/substrate/examples/research_sweep.py`
- `src/substrate/examples/spec_references/ensemble.py`

### Steps

1. In `src/substrate/examples/research_sweep.py`, replace line 31.

   Old:

```python
from substrate.models.model_call import ModelRequest, ModelUsage, Responder
```

   New:

```python
from substrate.language_models.model_call import ModelRequest, ModelUsage, Responder
```

2. In `src/substrate/examples/spec_references/ensemble.py`, replace line 14 (line 37 at `fbddbee4`).

   Old:

```python
from substrate.models.model_call import Responder, ModelRequest
```

   New:

```python
from substrate.language_models.model_call import Responder, ModelRequest
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/examples/research_sweep.py src/substrate/examples/spec_references/ensemble.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' src/substrate/examples/research_sweep.py src/substrate/examples/spec_references/ensemble.py"` returns 0.
- `grep -c '^from substrate\.language_models\.model_call import ModelRequest, ModelUsage, Responder$' src/substrate/examples/research_sweep.py` prints `1`.
- `grep -c '^from substrate\.language_models\.model_call import Responder, ModelRequest$' src/substrate/examples/spec_references/ensemble.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/research_sweep.py src/substrate/examples/spec_references/ensemble.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/research_sweep.py src/substrate/examples/spec_references/ensemble.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/research_sweep.py src/substrate/examples/spec_references/ensemble.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/spec_references/test_reference_topologies.py tests/test_installed_public_examples.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both modules import from `substrate.language_models.model_call`, and every command above returns 0.

## notes

- Inventory instance M1 (importers), I-7; deck section "Cross-package", examples.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
