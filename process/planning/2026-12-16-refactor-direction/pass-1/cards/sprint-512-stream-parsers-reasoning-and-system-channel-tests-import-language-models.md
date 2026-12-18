# Sprint 512 — the stream-parser reasoning and system-channel tests import language_models

```yaml
---
id: 512
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +5. Written against substrate `fbddbee4` as cards 369–391 leave it. Card 187, merged at `fbddbee4`, gave `test_system_channel_requests.py` its docstring; no card changes `test_stream_parsers_reasoning.py`.

## scope

Change the `substrate.models` imports of `tests/agents/models/test_stream_parsers_reasoning.py` and `tests/agents/models/test_system_channel_requests.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 385, 386, 387)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_stream_parsers_reasoning.py` (70 lines)
- `tests/agents/models/test_system_channel_requests.py` (30 lines)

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

- `tests/agents/models/test_stream_parsers_reasoning.py`
- `tests/agents/models/test_system_channel_requests.py`

### Steps

1. In `tests/agents/models/test_stream_parsers_reasoning.py`, replace line 8. Lines 9–18 (the ten names and the closing parenthesis) stay.

   Old:

```python
from substrate.models.command_line.stream_parsers import (
```

   New:

```python
from substrate.language_models.command_line.stream_parsers import (
```

2. In `tests/agents/models/test_system_channel_requests.py`, replace lines 7–8.

   Old:

```python
from substrate.models.command_line.responder import CommandLineResponder
from substrate.models.ollama.responder import OllamaResponder
```

   New:

```python
from substrate.language_models.command_line.responder import CommandLineResponder
from substrate.language_models.ollama.responder import OllamaResponder
```

3. `uv run --locked --extra dev --python 3.12 ruff format tests/agents/models/test_stream_parsers_reasoning.py tests/agents/models/test_system_channel_requests.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/agents/models/test_stream_parsers_reasoning.py tests/agents/models/test_system_channel_requests.py"` returns 0.
- `sed -n 8p tests/agents/models/test_stream_parsers_reasoning.py` prints `from substrate.language_models.command_line.stream_parsers import (`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_stream_parsers_reasoning.py tests/agents/models/test_system_channel_requests.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_stream_parsers_reasoning.py tests/agents/models/test_system_channel_requests.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_stream_parsers_reasoning.py tests/agents/models/test_system_channel_requests.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `6 passed`, as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7). The reasoning test compares parser output with `==` against `StreamThinking`, `StreamText` and the other item classes; they are the same classes at both paths (card 386), so equality is unchanged.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
