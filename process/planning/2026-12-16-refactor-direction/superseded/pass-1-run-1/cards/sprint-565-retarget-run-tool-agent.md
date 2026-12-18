# Sprint 565 — retarget the run-tool-agent script to language_models

```yaml
---
id: 565
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +29. Written against substrate `fbddbee4` as cards 369–391 leave it; no earlier card changes the file.

## scope

Change the `substrate.models.ollama.responder` import of `scripts/run_tool_agent.py` to `substrate.language_models.ollama.responder`. The property to check: the script does not name `substrate.models`, and `tests/scripts/test_run_tool_agent.py` passes.

## prerequisites

- 391 (and through it 385: `substrate.language_models.ollama.responder`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `scripts/run_tool_agent.py` (112 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Only line 12 changes.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `scripts/run_tool_agent.py`

### Steps

1. In `scripts/run_tool_agent.py`, replace line 12.

   Old:

```python
from substrate.models.ollama.responder import OllamaResponder
```

   New:

```python
from substrate.language_models.ollama.responder import OllamaResponder
```

2. `uv run --locked --extra dev --python 3.12 ruff format scripts/run_tool_agent.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' scripts/run_tool_agent.py"` returns 0.
- `grep -c '^from substrate\.language_models\.ollama\.responder import OllamaResponder$' scripts/run_tool_agent.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check scripts/run_tool_agent.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/run_tool_agent.py`
- `uv run --locked --extra dev --python 3.12 mypy scripts/run_tool_agent.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/scripts/test_run_tool_agent.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

The script imports `OllamaResponder` from `substrate.language_models.ollama.responder`, and every command above returns 0.

## notes

- Inventory instance M1 (importers), I-7.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
