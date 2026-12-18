# Sprint 514 — the drafter-failure and token-count tests import language_models

```yaml
---
id: 514
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +7. Written against substrate `fbddbee4` as cards 369–391 leave it. Card 190, merged at `fbddbee4`, gave `test_coding_flow_drafter_failure.py` its docstring; no pending card changes either file.

## scope

Change the `substrate.models` import of `tests/agents/patterns/test_coding_flow_drafter_failure.py` and of `tests/agents/test_token_count.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 375, 381)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/patterns/test_coding_flow_drafter_failure.py` (48 lines)
- `tests/agents/test_token_count.py` (13 lines)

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

- `tests/agents/patterns/test_coding_flow_drafter_failure.py`
- `tests/agents/test_token_count.py`

### Steps

1. In `tests/agents/patterns/test_coding_flow_drafter_failure.py`, replace line 7.

   Old:

```python
from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage
```

   New:

```python
from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage
```

2. In `tests/agents/test_token_count.py`, replace line 5.

   Old:

```python
from substrate.models.token_count import CLAUDE_FACTOR, count_tokens
```

   New:

```python
from substrate.language_models.token_count import CLAUDE_FACTOR, count_tokens
```

3. `uv run --locked --extra dev --python 3.12 ruff format tests/agents/patterns/test_coding_flow_drafter_failure.py tests/agents/test_token_count.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/agents/patterns/test_coding_flow_drafter_failure.py tests/agents/test_token_count.py"` returns 0.
- `sed -n 5p tests/agents/test_token_count.py` prints `from substrate.language_models.token_count import CLAUDE_FACTOR, count_tokens`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/patterns/test_coding_flow_drafter_failure.py tests/agents/test_token_count.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/patterns/test_coding_flow_drafter_failure.py tests/agents/test_token_count.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_coding_flow_drafter_failure.py tests/agents/test_token_count.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `5 passed`, as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7).
- The drafter test compares events against `tests.support.model_call_stubs.USAGE`, built from the old path until card 521; `ModelUsage` is the same class at both paths (card 375), so `==` and `isinstance` are unchanged.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
