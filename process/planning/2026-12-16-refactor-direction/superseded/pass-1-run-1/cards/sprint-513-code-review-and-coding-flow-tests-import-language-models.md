# Sprint 513 — the code-review and coding-flow tests import language_models

```yaml
---
id: 513
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +6. Written against substrate `fbddbee4` as cards 369–391 leave it. Cards 066, 067, 144 and 188, merged at `fbddbee4`, changed `test_code_review.py` or its imports earlier; no pending card changes either file.

## scope

Change the `substrate.models` import of `tests/agents/patterns/test_code_review.py` and of `tests/agents/patterns/test_coding_flow.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 375, 377)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/patterns/test_code_review.py` (117 lines)
- `tests/agents/patterns/test_coding_flow.py` (208 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only one import line changes in each file; no test is added, removed or skipped.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/patterns/test_code_review.py`
- `tests/agents/patterns/test_coding_flow.py`

### Steps

1. In `tests/agents/patterns/test_code_review.py`, replace line 9.

   Old:

```python
from substrate.models.deterministic_responder import DeterministicResponder
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
```

2. In `tests/agents/patterns/test_coding_flow.py`, replace line 13.

   Old:

```python
from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage
```

   New:

```python
from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage
```

3. `uv run --locked --extra dev --python 3.12 ruff format tests/agents/patterns/test_code_review.py tests/agents/patterns/test_coding_flow.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/agents/patterns/test_code_review.py tests/agents/patterns/test_coding_flow.py"` returns 0.
- `sed -n 9p tests/agents/patterns/test_code_review.py` prints `from substrate.language_models.deterministic_responder import DeterministicResponder`.
- `sed -n 13p tests/agents/patterns/test_coding_flow.py` prints `from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/patterns/test_code_review.py tests/agents/patterns/test_coding_flow.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/patterns/test_code_review.py tests/agents/patterns/test_coding_flow.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_code_review.py tests/agents/patterns/test_coding_flow.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- On the machine the card was written on (Ollama reachable, coders present) the pytest command reported `18 passed` at `fbddbee4`, in about 75 seconds: the coding-flow gate runs ruff, mypy and pytest in a subprocess. Where Ollama or the coders are absent, `test_walkthrough_ensemble_closes_the_loop` skips itself and the command still exits 0. The builder reports which result it saw; it matches the result before the card on the same machine.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7).
- `_VerdictJudge` in `test_code_review.py` subclasses `DeterministicResponder`; the class is the same object at both paths (card 377).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
