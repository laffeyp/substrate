# Sprint 510 — the Ollama stream and stream-tools tests import language_models

```yaml
---
id: 510
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +3. Written against substrate `fbddbee4` as cards 369–391 leave it. Card 185, merged at `fbddbee4`, gave `test_ollama_stream.py` its docstring; no card changes `test_ollama_stream_tools.py`.

## scope

Change the `substrate.models` imports of `tests/agents/models/test_ollama_stream.py` and `tests/agents/models/test_ollama_stream_tools.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 385)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_ollama_stream.py` (31 lines)
- `tests/agents/models/test_ollama_stream_tools.py` (150 lines)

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

- `tests/agents/models/test_ollama_stream.py`
- `tests/agents/models/test_ollama_stream_tools.py`

### Steps

1. In `tests/agents/models/test_ollama_stream.py`, replace line 9.

   Old:

```python
from substrate.models.ollama.responder import OllamaResponder
```

   New:

```python
from substrate.language_models.ollama.responder import OllamaResponder
```

2. In `tests/agents/models/test_ollama_stream_tools.py`, replace lines 12–13.

   Old:

```python
from substrate.models.ollama.responder import OllamaResponder
from substrate.models.ollama.responder import ToolStreamEvent
```

   New:

```python
from substrate.language_models.ollama.responder import OllamaResponder
from substrate.language_models.ollama.responder import ToolStreamEvent
```

3. `uv run --locked --extra dev --python 3.12 ruff format tests/agents/models/test_ollama_stream.py tests/agents/models/test_ollama_stream_tools.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/agents/models/test_ollama_stream.py tests/agents/models/test_ollama_stream_tools.py"` returns 0.
- `grep -c '^from substrate\.language_models\.ollama\.responder import' tests/agents/models/test_ollama_stream_tools.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_ollama_stream.py tests/agents/models/test_ollama_stream_tools.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_ollama_stream.py tests/agents/models/test_ollama_stream_tools.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_ollama_stream.py tests/agents/models/test_ollama_stream_tools.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `7 passed`, as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
