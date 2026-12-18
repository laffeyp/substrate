# Sprint 515 — the model-step wrap-up and tool-loop tests import language_models

```yaml
---
id: 515
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +8. Written against substrate `fbddbee4` as cards 369–391 leave it. Cards 067, 068, 143 and 192, merged at `fbddbee4`, changed `test_tool_loop.py` or its imports earlier; no pending card changes either file.

## scope

Change the `substrate.models` import of `tests/agents/tool_loop/test_model_step_wrap_up.py` and of `tests/agents/tool_loop/test_tool_loop.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 375)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/tool_loop/test_model_step_wrap_up.py` (28 lines)
- `tests/agents/tool_loop/test_tool_loop.py` (365 lines)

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

- `tests/agents/tool_loop/test_model_step_wrap_up.py`
- `tests/agents/tool_loop/test_tool_loop.py`

### Steps

1. In `tests/agents/tool_loop/test_model_step_wrap_up.py`, replace line 9, and in `tests/agents/tool_loop/test_tool_loop.py`, replace line 8. Both lines read the same.

   Old:

```python
from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage
```

   New:

```python
from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage
```

2. `uv run --locked --extra dev --python 3.12 ruff format tests/agents/tool_loop/test_model_step_wrap_up.py tests/agents/tool_loop/test_tool_loop.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/agents/tool_loop/test_model_step_wrap_up.py tests/agents/tool_loop/test_tool_loop.py"` returns 0.
- `sed -n 9p tests/agents/tool_loop/test_model_step_wrap_up.py` prints `from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage`.
- `sed -n 8p tests/agents/tool_loop/test_tool_loop.py` prints `from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tool_loop/test_model_step_wrap_up.py tests/agents/tool_loop/test_tool_loop.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tool_loop/test_model_step_wrap_up.py tests/agents/tool_loop/test_tool_loop.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tool_loop/test_model_step_wrap_up.py tests/agents/tool_loop/test_tool_loop.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `17 passed`, as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7). `ModelUsage` is a record kind; its name, not its module, is what the record stores, so the tool-loop records are unchanged.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
