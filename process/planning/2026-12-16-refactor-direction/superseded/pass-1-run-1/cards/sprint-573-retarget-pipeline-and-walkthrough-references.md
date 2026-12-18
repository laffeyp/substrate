# Sprint 573 — retarget the pipeline reference and the walkthrough runner to language_models

```yaml
---
id: 573
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +37 (cross-package: examples). Written against substrate `fbddbee4` as cards 241 and 369–391 leave it. Card 241 replaces `spec_references/pipeline.py` lines 3–37 with one line (every later line 34 higher) and `spec_references/walkthrough.py` lines 3–19 with one line (every later line 16 higher). The line numbers below are the ones after 241.

## scope

Change the `substrate.models.` imports of `src/substrate/examples/spec_references/pipeline.py` and `src/substrate/examples/spec_references/walkthrough.py` to `substrate.language_models.`. The property to check: neither file names `substrate.models`, and the reference-topology and installed-examples tests pass.

## prerequisites

- 241 (the docstrings of both files; this card's line numbers follow it)
- 391 (and through it 375 and 385)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/spec_references/pipeline.py` (239 lines, as card 241 leaves it)
- `src/substrate/examples/spec_references/walkthrough.py` (188 lines, as card 241 leaves it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only import lines change.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/spec_references/pipeline.py`
- `src/substrate/examples/spec_references/walkthrough.py`

### Steps

1. In `src/substrate/examples/spec_references/pipeline.py`, replace line 17 (line 51 at `fbddbee4`).

   Old:

```python
from substrate.models.model_call import Responder, ModelRequest
```

   New:

```python
from substrate.language_models.model_call import Responder, ModelRequest
```

2. In `src/substrate/examples/spec_references/walkthrough.py`, replace lines 19–20 (35–36 at `fbddbee4`).

   Old:

```python
from substrate.models.model_call import ModelRequest
from substrate.models.ollama.responder import OllamaResponder
```

   New:

```python
from substrate.language_models.model_call import ModelRequest
from substrate.language_models.ollama.responder import OllamaResponder
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/examples/spec_references/pipeline.py src/substrate/examples/spec_references/walkthrough.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' src/substrate/examples/spec_references/pipeline.py src/substrate/examples/spec_references/walkthrough.py"` returns 0.
- `grep -c '^from substrate\.language_models\.model_call import Responder, ModelRequest$' src/substrate/examples/spec_references/pipeline.py` prints `1`.
- `grep -c '^from substrate\.language_models\.' src/substrate/examples/spec_references/walkthrough.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/spec_references/pipeline.py src/substrate/examples/spec_references/walkthrough.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/spec_references/pipeline.py src/substrate/examples/spec_references/walkthrough.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/spec_references/pipeline.py src/substrate/examples/spec_references/walkthrough.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/spec_references/test_reference_topologies.py tests/test_installed_public_examples.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both modules import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers), I-7; deck section "Cross-package", examples.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
