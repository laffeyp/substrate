---
id: 017
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 017 — a streaming Responder yields stream items

## scope

`StreamingResponder.astream`, in `src/substrate_language_models/model_capabilities.py`, says what it yields: `StreamItem`, the type the parsers give, in place of `Any`.

## prerequisites

- 016 (gives `CommandLineResponder.astream` the same type)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_language_models/model_capabilities.py`
- `src/substrate_language_models/command_line/stream_parsers.py`, as card 015 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `isinstance(responder, StreamingResponder)` answers as it does today for each Responder.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_language_models/model_capabilities.py`

### Edits

Line numbers are those of the file at `de6c351f`, where it is `src/substrate/models/model_capabilities.py`; card 014 does not change its text.

Lines 7–12. Old:

```python
from collections.abc import AsyncIterator
from typing import Any, Protocol, runtime_checkable

from .exceptions import ContextLengthUnknown as ContextLengthUnknown
from .exceptions import IntrospectionUnavailable as IntrospectionUnavailable
from .model_call import ModelUsage
```

New:

```python
from collections.abc import AsyncIterator
from typing import Protocol, runtime_checkable

from .command_line.stream_parsers import StreamItem
from .exceptions import ContextLengthUnknown as ContextLengthUnknown
from .exceptions import IntrospectionUnavailable as IntrospectionUnavailable
from .model_call import ModelUsage
```

Line 34. Old:

```python
    def astream(self, prompt: str, *, system: str = "") -> AsyncIterator[Any]: ...
```

New:

```python
    def astream(self, prompt: str, *, system: str = "") -> AsyncIterator[StreamItem]: ...
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c 'import substrate_language_models.model_capabilities; import substrate_language_models'`
- `sh -c '! grep -nw "Any" src/substrate_language_models/model_capabilities.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_language_models/model_capabilities.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_language_models/model_capabilities.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_language_models/test_capability_protocols.py tests/substrate_language_models/test_metadata_probes.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: `StreamItem` exists and is used.
- 16: the type says what the stream holds, and mypy holds each user to it.

## done criteria

No `Any` is left in the module.

## notes

No import goes round: `stream_parsers.py` imports only the errors beside it, and `command_line/responder.py`, which the face of that folder loads, imports only `model_call.py` and the parsers.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
