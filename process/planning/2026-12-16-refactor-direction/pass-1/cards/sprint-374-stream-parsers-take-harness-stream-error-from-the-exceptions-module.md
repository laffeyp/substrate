# Sprint 374 — the stream parsers take HarnessStreamError from the exceptions module

```yaml
---
id: 374
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (second half, for `HarnessStreamError`). Written against substrate `fbddbee4` as card 373 leaves it.

## scope

Delete the class `HarnessStreamError` from `src/substrate/models/command_line/stream_parsers.py` and import it from `substrate.language_models.command_line.exceptions` under the same name. The property to check: `substrate.models.command_line.stream_parsers.HarnessStreamError is substrate.language_models.command_line.exceptions.HarnessStreamError`, and the module's `__all__` is unchanged.

## prerequisites

- 373

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/command_line/stream_parsers.py` (318 lines)
- `src/substrate/language_models/command_line/exceptions.py` (from 373)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- The docstring (lines 3–16) and `__all__` (lines 304–318) are not touched by this card.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/command_line/stream_parsers.py`

### Steps

1. In `src/substrate/models/command_line/stream_parsers.py`, delete lines 71–74: `class HarnessStreamError(RuntimeError):`, `    pass`, and the two blank lines after it, so that `def _text(content: Any) -> str:` follows `CURSOR_STREAM_JSON: Final[str] = "cursor-stream-json"` after two blank lines.
2. In the same file, replace line 22.

   Old:

```python
from typing import Any, Final
```

   New (three lines):

```python
from typing import Any, Final

from ...language_models.command_line.exceptions import HarnessStreamError
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/models/command_line/stream_parsers.py`.

### Content assertions

- `sh -c "! grep -q '^class HarnessStreamError' src/substrate/models/command_line/stream_parsers.py"` returns 0.
- `grep -c '^from \.\.\.language_models\.command_line\.exceptions import HarnessStreamError$' src/substrate/models/command_line/stream_parsers.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.command_line.stream_parsers as s, substrate.language_models.command_line.exceptions as x; assert s.HarnessStreamError is x.HarnessStreamError and 'HarnessStreamError' in s.__all__"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/command_line/stream_parsers.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/command_line/stream_parsers.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models/command_line/stream_parsers.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_stream_parsers.py tests/agents/models/test_stream_parsers_reasoning.py tests/agents/models/test_command_line_prompt_on_standard_input.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

`stream_parsers.py` defines no exception class, re-exports `HarnessStreamError` from its new home, and every command above returns 0.

## notes

- Inventory instance X5.
- The module's `__all__` names `HarnessStreamError`, so the plain import is an export under `mypy --strict`.
- `tests/agents/models/test_stream_parsers.py` imports the class from this module and keeps working through the re-export.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
