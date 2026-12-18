# Sprint 507 — the working-folder and ensemble tests import language_models

```yaml
---
id: 507
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck card 398. Written against substrate `fbddbee4` as cards 369–391 leave it. Cards 182 and 183, merged at `fbddbee4`, gave these files their docstrings; the lines below are as they left them.

## scope

Change the `substrate.models` imports of `tests/agents/models/test_command_line_responder_working_folder.py` and `tests/agents/models/test_ensemble.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 375, 378, 387)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_command_line_responder_working_folder.py` (25 lines)
- `tests/agents/models/test_ensemble.py` (117 lines)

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

- `tests/agents/models/test_command_line_responder_working_folder.py`
- `tests/agents/models/test_ensemble.py`

### Steps

1. In `tests/agents/models/test_command_line_responder_working_folder.py`, replace lines 11–12.

   Old:

```python
from substrate.models.model_call import ModelRequest
from substrate.models.command_line.responder import CommandLineResponder
```

   New:

```python
from substrate.language_models.model_call import ModelRequest
from substrate.language_models.command_line.responder import CommandLineResponder
```

2. In `tests/agents/models/test_ensemble.py`, replace lines 9–10.

   Old:

```python
from substrate.models.ensemble_responder import EnsembleResponder
from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage
```

   New:

```python
from substrate.language_models.ensemble_responder import EnsembleResponder
from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage
```

3. `uv run --locked --extra dev --python 3.12 ruff format tests/agents/models/test_command_line_responder_working_folder.py tests/agents/models/test_ensemble.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/agents/models/test_command_line_responder_working_folder.py tests/agents/models/test_ensemble.py"` returns 0.
- `grep -c '^from substrate\.language_models\.' tests/agents/models/test_ensemble.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_command_line_responder_working_folder.py tests/agents/models/test_ensemble.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_command_line_responder_working_folder.py tests/agents/models/test_ensemble.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_command_line_responder_working_folder.py tests/agents/models/test_ensemble.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `9 passed`, as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7). With this card and 502 (`test_respond_seam.py`), nothing imports the old `substrate.models.ensemble_responder`; its removal is row +43.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
