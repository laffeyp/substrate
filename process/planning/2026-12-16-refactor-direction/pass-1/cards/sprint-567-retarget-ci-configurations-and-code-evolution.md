# Sprint 567 — retarget the ci-configurations and code-evolution examples to language_models

```yaml
---
id: 567
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +31 (cross-package: examples). Written against substrate `fbddbee4` as cards 270, 271 and 369–391 leave it. Card 270 replaces `ci_configurations.py` lines 3–10 with one line (every later line 7 higher); card 271 replaces `code_evolution.py` lines 3–46 with one line (every later line 43 higher). The line numbers below are the ones after those cards.

## scope

Change the `substrate.models.` imports of `src/substrate/examples/ci_configurations.py` and `src/substrate/examples/code_evolution.py` to `substrate.language_models.`. The property to check: neither file names `substrate.models`, and the examples' tests pass.

## prerequisites

- 270, 271 (the docstrings of the two files; this card's line numbers follow them)
- 391 (and through it 375, 377, 385)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/ci_configurations.py` (71 lines, as card 270 leaves it)
- `src/substrate/examples/code_evolution.py` (280 lines, as card 271 leaves it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only import lines change; the committed CI records the configurations build are unchanged, since each name is one object at both paths (cards 375, 377, 385).
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/ci_configurations.py`
- `src/substrate/examples/code_evolution.py`

### Steps

1. In `src/substrate/examples/ci_configurations.py`, replace line 19 (line 26 at `fbddbee4`).

   Old:

```python
from substrate.models.deterministic_responder import DeterministicResponder
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
```

2. In `src/substrate/examples/code_evolution.py`, replace lines 17–19 (60–62 at `fbddbee4`).

   Old:

```python
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.ollama.responder import OllamaResponder
from substrate.models.model_call import Responder, ModelRequest, ModelUsage
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
from substrate.language_models.ollama.responder import OllamaResponder
from substrate.language_models.model_call import Responder, ModelRequest, ModelUsage
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/examples/ci_configurations.py src/substrate/examples/code_evolution.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' src/substrate/examples/ci_configurations.py src/substrate/examples/code_evolution.py"` returns 0.
- `grep -c '^from substrate\.language_models\.' src/substrate/examples/code_evolution.py` prints `3`.
- `grep -c '^from substrate\.language_models\.deterministic_responder import DeterministicResponder$' src/substrate/examples/ci_configurations.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/ci_configurations.py src/substrate/examples/code_evolution.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/ci_configurations.py src/substrate/examples/code_evolution.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/ci_configurations.py src/substrate/examples/code_evolution.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_examples_are_declarations.py tests/examples/test_golden_master.py tests/examples/test_code_evolution.py tests/examples/test_code_evolution_declared.py tests/examples/code_evolution/test_code_evolution_join.py -q`

## observation contract

- No record changes by design. `tests/examples/test_golden_master.py` compares the CI configurations' runs with the committed records. The full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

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
