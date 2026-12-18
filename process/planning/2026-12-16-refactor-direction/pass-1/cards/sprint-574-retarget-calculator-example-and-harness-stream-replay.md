# Sprint 574 — retarget the calculator example and the harness-stream replay helper to language_models

```yaml
---
id: 574
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +38 (cross-package: examples, testing_support). Written against substrate `fbddbee4` as cards 369–391 leave it. No earlier card changes either file: card 404 runs `mypy` on `examples/tool_loop/calculator.py` without editing it, and card 387 names `harness_stream_replay.py` as context only.

## scope

Change the `substrate.models.` imports of `src/substrate/examples/tool_loop/calculator.py` and `src/substrate/testing_support/harness_stream_replay.py` to `substrate.language_models.`. The property to check: neither file names `substrate.models`, and the stream-parser and installed-examples tests pass.

## prerequisites

- 391 (and through it 375, 385, 387)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/tool_loop/calculator.py` (61 lines)
- `src/substrate/testing_support/harness_stream_replay.py` (18 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only import lines change.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/tool_loop/calculator.py`
- `src/substrate/testing_support/harness_stream_replay.py`

### Steps

1. In `src/substrate/examples/tool_loop/calculator.py`, replace lines 14–15.

   Old:

```python
from substrate.models.model_call import Responder
from substrate.models.ollama.responder import OllamaResponder
```

   New:

```python
from substrate.language_models.model_call import Responder
from substrate.language_models.ollama.responder import OllamaResponder
```

2. In `src/substrate/testing_support/harness_stream_replay.py`, replace line 8.

   Old:

```python
from substrate.models.command_line.responder import CommandLineResponder
```

   New:

```python
from substrate.language_models.command_line.responder import CommandLineResponder
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/examples/tool_loop/calculator.py src/substrate/testing_support/harness_stream_replay.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' src/substrate/examples/tool_loop/calculator.py src/substrate/testing_support/harness_stream_replay.py"` returns 0.
- `grep -c '^from substrate\.language_models\.' src/substrate/examples/tool_loop/calculator.py` prints `2`.
- `grep -c '^from substrate\.language_models\.command_line\.responder import CommandLineResponder$' src/substrate/testing_support/harness_stream_replay.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/tool_loop/calculator.py src/substrate/testing_support/harness_stream_replay.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/tool_loop/calculator.py src/substrate/testing_support/harness_stream_replay.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/tool_loop/calculator.py src/substrate/testing_support/harness_stream_replay.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_stream_parsers.py tests/test_installed_public_examples.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both modules import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers), I-7; deck section "Cross-package", examples and testing_support.
- `harness_stream_replay.py` has no module docstring and is not this chunk's to give one; the testing_support deck (309–311) leaves it as it is.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
