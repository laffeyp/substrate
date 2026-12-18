# Sprint 578 — retarget the tool loop's model step to language_models

```yaml
---
id: 578
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +42 (cross-package: topologies). Written against substrate `fbddbee4` as cards 404 and 369–391 leave it. Card 404 changes line 7, inserts a line after line 11 and changes the `ModelStep` line; lines 10 and 11, which this card changes, keep their numbers.

## scope

Change the two `substrate.models.` imports of `src/substrate/topologies/tool_loop/model_step.py` to `substrate.language_models.`. The property to check: the file does not name `substrate.models`, and the tool-loop tests pass.

## prerequisites

- 404 (changes the same file)
- 391 (and through it 375 and 376)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topologies/tool_loop/model_step.py` (153 lines, as card 404 leaves it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Only lines 10 and 11 change. `ToolCallingResponder` is one class at both paths (card 376), so the `isinstance(responder, ToolCallingResponder)` check at line 109 picks the same branch as before.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/tool_loop/model_step.py`

### Steps

1. In `src/substrate/topologies/tool_loop/model_step.py`, replace lines 10–11.

   Old:

```python
from substrate.models.model_call import ModelRequest, Responder
from substrate.models.model_capabilities import ToolCallingResponder
```

   New:

```python
from substrate.language_models.model_call import ModelRequest, Responder
from substrate.language_models.model_capabilities import ToolCallingResponder
```

   Line 12, `from substrate.producer import Body` (inserted by card 404), stays.

2. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/topologies/tool_loop/model_step.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' src/substrate/topologies/tool_loop/model_step.py"` returns 0.
- `grep -c '^from substrate\.language_models\.' src/substrate/topologies/tool_loop/model_step.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/tool_loop/model_step.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/tool_loop/model_step.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/tool_loop/model_step.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tool_loop/test_model_step_wrap_up.py tests/agents/tool_loop/test_tool_loop.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

The model step imports from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers), I-7; deck section "Cross-package", topologies.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
