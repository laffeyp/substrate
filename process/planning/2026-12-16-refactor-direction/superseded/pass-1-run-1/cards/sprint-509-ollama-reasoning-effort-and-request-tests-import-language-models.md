# Sprint 509 — the Ollama reasoning-effort and request tests import language_models

```yaml
---
id: 509
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +2. Written against substrate `fbddbee4` as cards 369–391 leave it; no card changes either file before this one.

## scope

Change the `substrate.models` imports of `tests/agents/models/test_ollama_reasoning_effort.py` and `tests/agents/models/test_ollama_request.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 385)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_ollama_reasoning_effort.py` (66 lines)
- `tests/agents/models/test_ollama_request.py` (27 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only import lines change; no test is added, removed or skipped.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_ollama_reasoning_effort.py`
- `tests/agents/models/test_ollama_request.py`

### Steps

1. In `tests/agents/models/test_ollama_reasoning_effort.py`, replace lines 8–9.

   Old:

```python
from substrate.models.ollama.responder import OllamaResponder
from substrate.models.ollama.responder import ollama_think_field
```

   New:

```python
from substrate.language_models.ollama.responder import OllamaResponder
from substrate.language_models.ollama.responder import ollama_think_field
```

2. In `tests/agents/models/test_ollama_request.py`, replace line 7, indented four spaces (an import inside the test function).

   Old:

```python
    from substrate.models.ollama.responder import OllamaResponder
```

   New:

```python
    from substrate.language_models.ollama.responder import OllamaResponder
```

3. `uv run --locked --extra dev --python 3.12 ruff format tests/agents/models/test_ollama_reasoning_effort.py tests/agents/models/test_ollama_request.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/agents/models/test_ollama_reasoning_effort.py tests/agents/models/test_ollama_request.py"` returns 0.
- `grep -c '^from substrate\.language_models\.ollama\.responder import' tests/agents/models/test_ollama_reasoning_effort.py` prints `2`.
- `grep -c '^    from substrate\.language_models\.ollama\.responder import OllamaResponder$' tests/agents/models/test_ollama_request.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_ollama_reasoning_effort.py tests/agents/models/test_ollama_request.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_ollama_reasoning_effort.py tests/agents/models/test_ollama_request.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_ollama_reasoning_effort.py tests/agents/models/test_ollama_request.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `17 passed`, as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7). The two separate imports from one module in step 1 stay two lines, as they are today; the card changes paths, not import layout.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
