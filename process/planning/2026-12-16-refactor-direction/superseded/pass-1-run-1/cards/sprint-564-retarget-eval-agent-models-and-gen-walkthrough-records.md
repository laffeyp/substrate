# Sprint 564 — retarget the eval-agent-models and walkthrough-records scripts to language_models

```yaml
---
id: 564
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +28. Written against substrate `fbddbee4` as cards 369–391 leave it; no earlier card changes either file (card 238 names `scripts/gen_walkthrough_records.py` as context only).

## scope

Change the `substrate.models.` import of `scripts/eval_agent_models.py` and `scripts/gen_walkthrough_records.py` to `substrate.language_models.`. The property to check: neither script names `substrate.models`, and both import.

## prerequisites

- 391 (and through it 377 and 385: `substrate.language_models.deterministic_responder`, `.ollama.responder`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `scripts/eval_agent_models.py` (134 lines)
- `scripts/gen_walkthrough_records.py` (72 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only one import line in each file changes; the walkthrough records the second script writes are unchanged, since `DeterministicResponder` is one class at both paths (card 377).
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `scripts/eval_agent_models.py`
- `scripts/gen_walkthrough_records.py`

### Steps

1. In `scripts/eval_agent_models.py`, replace line 25.

   Old:

```python
from substrate.models.ollama.responder import OllamaResponder
```

   New:

```python
from substrate.language_models.ollama.responder import OllamaResponder
```

2. In `scripts/gen_walkthrough_records.py`, replace line 12.

   Old:

```python
from substrate.models.deterministic_responder import DeterministicResponder
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
```

3. `uv run --locked --extra dev --python 3.12 ruff format scripts/eval_agent_models.py scripts/gen_walkthrough_records.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' scripts/eval_agent_models.py scripts/gen_walkthrough_records.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import sys; sys.path.insert(0, 'scripts'); import eval_agent_models, gen_walkthrough_records, substrate.language_models as m; assert eval_agent_models.OllamaResponder is m.OllamaResponder and gen_walkthrough_records.DeterministicResponder is m.DeterministicResponder"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check scripts/eval_agent_models.py scripts/gen_walkthrough_records.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/eval_agent_models.py scripts/gen_walkthrough_records.py`
- `uv run --locked --extra dev --python 3.12 mypy scripts/eval_agent_models.py scripts/gen_walkthrough_records.py`

No test imports either script (`git grep -lF eval_agent_models -- '*.py'` and `git grep -lF gen_walkthrough_records -- '*.py'` name only the script itself); the import assertion above stands in for one.

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both scripts import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers), I-7.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
