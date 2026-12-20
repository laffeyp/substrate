---
id: 018
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 018 — a stand-in model keeps what it was asked

## scope

`tests/support/model_call_stubs.py` gains `Remembers`, a `Says` that keeps each request it answers in `requests`. The tests of the examples that check a prompt import it and write no stand-in of their own.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/support/model_call_stubs.py`

## signal contract

### Emits

- none; no Topology runs

### Consumes

- the files under `context_files`

### Invariants

- `Says`, `Raises`, `USAGE` and `drain` do not change.

## artifact contract

### Files created

- none

### Files modified

- `tests/support/model_call_stubs.py`

### Edits

Line numbers are those of the file at `27931d79`.

**`tests/support/model_call_stubs.py`**, line 3. Old:

```python
"""Stub model Responders that raise or answer one text, and a helper that drains a body."""
```

New:

```python
"""Stub model Responders that raise, answer or keep what they are asked, and a body's drain."""
```

**`tests/support/model_call_stubs.py`**, line 28. Old:

```python
def drain(body: Any, inp: dict[str, Any]) -> list[Any]:
```

New:

```python
class Remembers(Says):
    def __init__(self, text: str) -> None:
        super().__init__(text)
        self.requests: list[ModelRequest] = []

    async def respond(self, request: ModelRequest) -> ModelResponse:
        self.requests.append(request)
        return await super().respond(request)


def drain(body: Any, inp: dict[str, Any]) -> list[Any]:
```

### Content assertions

- It answers its text and keeps the request, and a second one starts with none:

```
uv run --locked --extra dev --python 3.12 python -c '
import asyncio
from substrate.models.model_call import ModelRequest
from tests.support.model_call_stubs import Remembers
model, asked = Remembers("yes"), ModelRequest(prompt="Is it?")
assert asyncio.run(model.respond(asked)).text == "yes"
assert model.requests == [asked] and Remembers("no").requests == []
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/support/model_call_stubs.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/support/model_call_stubs.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topologies/coding_flow/test_coding_flow_drafter_failure.py` returns 0

## observation contract

None; the assertion that runs the class is the check.

## rules

- 7: a stand-in that tests of several folders share is in `tests/support/`.
- 12: `Says` answers; `Remembers` adds only the requests.
- 15: it is a `Says`, and each one has its own list, set in its `__init__`.

## done criteria

A test reads `model.requests[0].prompt` to see what a body asked.

## notes

Cards 113, 114 and 250 each wrote one. Their writers import this one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
