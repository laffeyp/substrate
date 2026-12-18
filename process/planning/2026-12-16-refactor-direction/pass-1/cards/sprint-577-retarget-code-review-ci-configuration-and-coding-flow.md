# Sprint 577 — retarget the code-review CI configuration and the coding-flow topology to language_models

```yaml
---
id: 577
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +41 (cross-package: topologies). Written against substrate `fbddbee4` as cards 401, 402, 404 and 369–391 leave it. Card 402 replaces `code_review/ci_configuration.py` lines 3–6 with one line (every later line 3 higher); card 401 replaces `coding_flow/__init__.py` lines 3–30 with one line (every later line 27 higher). Card 404 changes `coding_flow/__init__.py` line 14 and lines below 17 without adding or removing a line above line 31, so the numbers below are the ones after 401 and 402.

## scope

Change the `models.` imports of `src/substrate/topologies/code_review/ci_configuration.py` (absolute) and `src/substrate/topologies/coding_flow/__init__.py` (relative) to `language_models.`. The property to check: neither file imports from `substrate.models` or `...models`, and the code-review and coding-flow tests pass.

## prerequisites

- 402 (changes `code_review/ci_configuration.py`)
- 401, 404 (both change `coding_flow/__init__.py`)
- 391 (and through it 375, 377, 385)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topologies/code_review/ci_configuration.py` (24 lines, as card 402 leaves it)
- `src/substrate/topologies/coding_flow/__init__.py` (as cards 401 and 404 leave it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only import lines change; the code-review CI record is unchanged, since `DeterministicResponder` is one class at both paths (card 377).
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/code_review/ci_configuration.py`
- `src/substrate/topologies/coding_flow/__init__.py`

### Steps

1. In `src/substrate/topologies/code_review/ci_configuration.py`, replace line 9 (line 12 at `fbddbee4`).

   Old:

```python
from substrate.models.deterministic_responder import DeterministicResponder
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
```

2. In `src/substrate/topologies/coding_flow/__init__.py`, replace lines 15–17 (42–44 at `fbddbee4`).

   Old:

```python
from ...models.deterministic_responder import DeterministicResponder
from ...models.ollama.responder import OllamaResponder
from ...models.model_call import Responder, ModelRequest
```

   New:

```python
from ...language_models.deterministic_responder import DeterministicResponder
from ...language_models.ollama.responder import OllamaResponder
from ...language_models.model_call import Responder, ModelRequest
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/topologies/code_review/ci_configuration.py src/substrate/topologies/coding_flow/__init__.py`.

### Content assertions

- `sh -c "! grep -qE '(\.\.\.|substrate\.)models\.' src/substrate/topologies/code_review/ci_configuration.py src/substrate/topologies/coding_flow/__init__.py"` returns 0 (the pattern needs `...` or `substrate.` right before `models.`, so `language_models.` does not match it).
- `grep -c '^from \.\.\.language_models\.' src/substrate/topologies/coding_flow/__init__.py` prints `3`.
- `grep -c '^from substrate\.language_models\.deterministic_responder import DeterministicResponder$' src/substrate/topologies/code_review/ci_configuration.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/code_review/ci_configuration.py src/substrate/topologies/coding_flow/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/code_review/ci_configuration.py src/substrate/topologies/coding_flow/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/code_review/ci_configuration.py src/substrate/topologies/coding_flow/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_code_review_declared.py tests/agents/patterns/test_code_review_golden_master.py tests/agents/patterns/test_coding_flow.py tests/agents/patterns/test_coding_flow_declared.py -q`

## observation contract

- No record changes by design. `test_code_review_golden_master.py` compares the CI configuration's run with its committed record. The full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both modules import from `language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers), I-7; deck section "Cross-package", topologies.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
