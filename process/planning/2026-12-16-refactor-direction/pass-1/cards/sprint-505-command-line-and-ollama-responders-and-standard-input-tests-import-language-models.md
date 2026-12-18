# Sprint 505 — the command-line-and-Ollama and prompt-on-standard-input tests import language_models

```yaml
---
id: 505
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck card 396. Written against substrate `fbddbee4` as cards 369–391 leave it; no card changes either file before this one.

## scope

Change the `substrate.models` imports of `tests/agents/models/test_command_line_and_ollama_responders.py` and `tests/agents/models/test_command_line_prompt_on_standard_input.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 375, 385, 386, 387)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_command_line_and_ollama_responders.py` (33 lines)
- `tests/agents/models/test_command_line_prompt_on_standard_input.py` (76 lines)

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

- `tests/agents/models/test_command_line_and_ollama_responders.py`
- `tests/agents/models/test_command_line_prompt_on_standard_input.py`

### Steps

1. In `tests/agents/models/test_command_line_and_ollama_responders.py`, replace lines 8–9 and line 24, each indented four spaces (imports inside the test functions).

   Old (lines 8–9):

```python
    from substrate.models.command_line.responder import CommandLineResponder
    from substrate.models.model_call import ModelRequest
```

   New:

```python
    from substrate.language_models.command_line.responder import CommandLineResponder
    from substrate.language_models.model_call import ModelRequest
```

   Old (line 24):

```python
    from substrate.models.ollama.responder import OllamaResponder
```

   New:

```python
    from substrate.language_models.ollama.responder import OllamaResponder
```

2. In `tests/agents/models/test_command_line_prompt_on_standard_input.py`, replace lines 17–19.

   Old:

```python
from substrate.models.model_call import ModelRequest
from substrate.models.command_line.stream_parsers import StreamReply
from substrate.models.command_line.responder import CommandLineResponder
```

   New:

```python
from substrate.language_models.model_call import ModelRequest
from substrate.language_models.command_line.stream_parsers import StreamReply
from substrate.language_models.command_line.responder import CommandLineResponder
```

3. `uv run --locked --extra dev --python 3.12 ruff format tests/agents/models/test_command_line_and_ollama_responders.py tests/agents/models/test_command_line_prompt_on_standard_input.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/agents/models/test_command_line_and_ollama_responders.py tests/agents/models/test_command_line_prompt_on_standard_input.py"` returns 0.
- `grep -c 'from substrate\.language_models\.' tests/agents/models/test_command_line_and_ollama_responders.py` prints `3`.
- `grep -c '^from substrate\.language_models\.' tests/agents/models/test_command_line_prompt_on_standard_input.py` prints `3`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_command_line_and_ollama_responders.py tests/agents/models/test_command_line_prompt_on_standard_input.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_command_line_and_ollama_responders.py tests/agents/models/test_command_line_prompt_on_standard_input.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_command_line_and_ollama_responders.py tests/agents/models/test_command_line_prompt_on_standard_input.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `6 passed`, as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7).
- `test_command_line_and_ollama_responders.py` has no module docstring; that is a docstring-pass instance outside this deck and this card does not add one.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
