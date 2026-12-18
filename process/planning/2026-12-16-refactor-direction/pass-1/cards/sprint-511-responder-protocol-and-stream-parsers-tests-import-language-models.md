# Sprint 511 — the responder-protocol and stream-parser tests import language_models

```yaml
---
id: 511
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +4. Written against substrate `fbddbee4` as cards 369–391 leave it. Card 187, merged at `fbddbee4`, gave `test_stream_parsers.py` its docstring; no card changes `test_responder_protocol.py`.

## scope

Change the `substrate.models` imports of `tests/agents/models/test_responder_protocol.py` and `tests/agents/models/test_stream_parsers.py` to `substrate.language_models`; the stream-parser test takes `HarnessStreamError` from `substrate.language_models.command_line.exceptions`, its home since card 373. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 373, 375, 377, 386, 387)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_responder_protocol.py` (24 lines)
- `tests/agents/models/test_stream_parsers.py` (255 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only import lines change, plus the one line added in step 2; no test is added, removed or skipped.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_responder_protocol.py`
- `tests/agents/models/test_stream_parsers.py`

### Steps

1. In `tests/agents/models/test_responder_protocol.py`, replace four lines; each keeps its indentation.

   - Line 3, old `from substrate.models.model_call import Responder`, new:

```python
from substrate.language_models.model_call import Responder
```

   - Line 7, old `    from substrate.models.model_call import Responder as RefResponder`, new:

```python
    from substrate.language_models.model_call import Responder as RefResponder
```

   - Line 10, old `    from substrate.models.deterministic_responder import DeterministicResponder`, new:

```python
    from substrate.language_models.deterministic_responder import DeterministicResponder
```

   - Line 14, old `    from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage`, new:

```python
    from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage
```

2. In `tests/agents/models/test_stream_parsers.py`, replace lines 18–30.

   Old:

```python
from substrate.models.command_line.responder import CommandLineResponder
from substrate.models.command_line.stream_parsers import (
    CLAUDE_STREAM_JSON,
    CODEX_JSON,
    CURSOR_STREAM_JSON,
    ClaudeStreamParser,
    HarnessStreamError,
    StreamToolCall,
    StreamToolResult,
    StreamUsage,
    parser_for,
)
from substrate.models.model_call import ModelRequest
```

   New (fourteen lines; `HarnessStreamError` leaves the parenthesized list for its own line):

```python
from substrate.language_models.command_line.responder import CommandLineResponder
from substrate.language_models.command_line.exceptions import HarnessStreamError
from substrate.language_models.command_line.stream_parsers import (
    CLAUDE_STREAM_JSON,
    CODEX_JSON,
    CURSOR_STREAM_JSON,
    ClaudeStreamParser,
    StreamToolCall,
    StreamToolResult,
    StreamUsage,
    parser_for,
)
from substrate.language_models.model_call import ModelRequest
```

   Line 31, `from substrate.testing_support.harness_stream_replay import FIXTURES, REPLAY, replaying`, stays and becomes line 32. The file becomes 256 lines.

3. `uv run --locked --extra dev --python 3.12 ruff format tests/agents/models/test_responder_protocol.py tests/agents/models/test_stream_parsers.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/agents/models/test_responder_protocol.py tests/agents/models/test_stream_parsers.py"` returns 0.
- `grep -c '^from substrate\.language_models\.command_line\.exceptions import HarnessStreamError$' tests/agents/models/test_stream_parsers.py` prints `1`.
- `grep -c 'from substrate\.language_models\.' tests/agents/models/test_responder_protocol.py` prints `4`.
- `test "$(wc -l < tests/agents/models/test_stream_parsers.py | tr -d ' ')" = 256` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_responder_protocol.py tests/agents/models/test_stream_parsers.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_responder_protocol.py tests/agents/models/test_stream_parsers.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_responder_protocol.py tests/agents/models/test_stream_parsers.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `13 passed, 3 skipped`, as at `fbddbee4`; the three skips are `test_a_real_harness_write_is_read_from_its_stream`, which runs only with `SUBSTRATE_LIVE_DRIVER_TESTS=1`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, the stream-parser test takes `HarnessStreamError` from its exceptions module, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7); deck "Not written": a retarget takes exception names from the exceptions modules.
- `ClaudeStreamParser` is defined in `language_models/command_line/stream_parsers.py` and is not in its `__all__`; a direct import of a module-level name works all the same (card 386, note).
- `substrate.testing_support.harness_stream_replay` still imports the old path until its own retarget (row +38); `CommandLineResponder` is the same class at both paths.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
