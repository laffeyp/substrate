# Sprint 518 — the real-model demos and recursive-decomposition tests import language_models

```yaml
---
id: 518
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +11. Written against substrate `fbddbee4` as cards 369–391 leave it. Cards 206 and 071, 207, merged at `fbddbee4`, changed these files earlier; no pending card changes either file.

## scope

Change the `substrate.models` imports of `tests/examples/test_real_model_demos.py` and `tests/examples/test_recursive_decomposition.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass or skip as they do before the card.

## prerequisites

- 391 (and through it 375, 377, 385)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/test_real_model_demos.py` (311 lines)
- `tests/examples/test_recursive_decomposition.py` (93 lines)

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

- `tests/examples/test_real_model_demos.py`
- `tests/examples/test_recursive_decomposition.py`

### Steps

1. In `tests/examples/test_real_model_demos.py`, replace lines 11–12. Line 13, `from substrate.testing_support.responders import plain_respond_to`, stays.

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

2. In `tests/examples/test_recursive_decomposition.py`, replace line 9.

   Old:

```python
from substrate.models.deterministic_responder import DeterministicResponder
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
```

3. `uv run --locked --extra dev --python 3.12 ruff format tests/examples/test_real_model_demos.py tests/examples/test_recursive_decomposition.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/examples/test_real_model_demos.py tests/examples/test_recursive_decomposition.py"` returns 0.
- `grep -c '^from substrate\.language_models\.' tests/examples/test_real_model_demos.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_real_model_demos.py tests/examples/test_recursive_decomposition.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_real_model_demos.py tests/examples/test_recursive_decomposition.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_real_model_demos.py tests/examples/test_recursive_decomposition.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The outcome depends on the machine, as it does before the card. With Ollama reachable and `llama3.2:1b` and `qwen2.5:7b-instruct` present, the command reported `15 passed` at `fbddbee4` on the machine the card was written on (about 52 seconds): eleven in `test_real_model_demos.py`, four in `test_recursive_decomposition.py`. Without them, ten real-model tests skip themselves by `_require` and the rest pass. Either result exits 0; the builder reports which it saw.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7).
- `substrate.testing_support.responders` still imports the old `model_call` until its own retarget (row +39); the names are the same objects at both paths.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
