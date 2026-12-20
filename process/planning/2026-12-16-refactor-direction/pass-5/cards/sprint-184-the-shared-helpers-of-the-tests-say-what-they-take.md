---
id: 184
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 184 — the shared helpers of the tests say what they take

## scope

In `tests/support/`, `typed_ensemble.py` takes `deterministic` by name, `drain` of `model_call_stubs.py` says what a body is, and `typed_ensemble.py` and `pause_resume.py` import each part from its own module and not from the deprecated `definition.py`.

## prerequisites

- 014 (changes the imports of these files)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/support/typed_ensemble.py`, `model_call_stubs.py` and `pause_resume.py`
- `tests/topology/test_typed_topology.py`, lines 275–285

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No topology of the three files changes, so every committed frame that was made with them still fits.
- `pause_resume.py` still declares its event with `external`, the old form its tests are about until pass 6.

## artifact contract

### Files created

- none

### Files modified

- `tests/support/typed_ensemble.py`, `tests/support/model_call_stubs.py`, `tests/support/pause_resume.py`
- `tests/topology/test_typed_topology.py`, two calls

### Edits

**`typed_ensemble.py`**. Old:

```python
from substrate.producer.definition import Producer
from substrate.topology.definition import Initial, Topology
from substrate.trigger import Once, Trigger
from substrate.predicate.definition import completed
```

New:

```python
from substrate.predicate.predicate import completed
from substrate.producer.producer import Producer
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Once, Trigger
```

Old:

```python
def member(
    name: str, question: str, responder: Responder, deterministic: bool
) -> Producer[None, Candidate]:
```

New:

```python
def member(
    name: str, question: str, responder: Responder, *, deterministic: bool
) -> Producer[None, Candidate]:
```

Old:

```python
def adjudicator(
    question: str, responder: Responder, deterministic: bool
) -> Producer[Adjudicate, Verdict]:
```

New:

```python
def adjudicator(
    question: str, responder: Responder, *, deterministic: bool
) -> Producer[Adjudicate, Verdict]:
```

Old:

```python
    ms = tuple(member(n, question, r, deterministic) for n, r in members.items())
    adj = adjudicator(question, judge, deterministic)
```

New:

```python
    ms = tuple(member(n, question, r, deterministic=deterministic) for n, r in members.items())
    adj = adjudicator(question, judge, deterministic=deterministic)
```

**`test_typed_topology.py`**. Old:

```python
    pinned = adjudicator("q", _judge(), True)
```

New:

```python
    pinned = adjudicator("q", _judge(), deterministic=True)
```

Old:

```python
    assert member("m0", "q", _judge(), True).kind == "answer-m0"
```

New:

```python
    assert member("m0", "q", _judge(), deterministic=True).kind == "answer-m0"
```

**`model_call_stubs.py`**. Old:

```python
import asyncio
from typing import Any
```

New:

```python
import asyncio
from collections.abc import AsyncIterator, Callable
```

Old:

```python
def drain(body: Any, inp: dict[str, Any]) -> list[Any]:
    async def go() -> list[Any]:
        return [e async for e in body(inp)]

    return asyncio.run(go())
```

New:

```python
def drain(
    body: Callable[[dict[str, object]], AsyncIterator[object]], given: dict[str, object]
) -> list[object]:
    async def collect() -> list[object]:
        return [event async for event in body(given)]

    return asyncio.run(collect())
```

**`pause_resume.py`**. Old:

```python
from substrate.producer.definition import Producer
from substrate.topology.definition import Initial, Topology
```

New:

```python
from substrate.producer.producer import Producer
from substrate.topology.topology import Initial, Topology
```

### Content assertions

- `sh -c '! grep -nE "\.definition import" tests/support/*.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/support tests/topology/test_typed_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,PT011 tests/support` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/support tests/topology/test_typed_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_typed_topology.py tests/example_topologies/best_of_n_verified/test_verification.py tests/runtime/test_resume.py tests/runtime/test_append_at_rest.py tests/runtime/test_external_event.py tests/record/test_record_runs.py tests/record/test_runs_on_a_record.py tests/substrate_command_line/test_resume.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 14: a switch is named where it is given.
- 16: a body and what it is given have types.

## done criteria

`tests/support/` has no finding under any code of the standard that applies to tests.

## notes

The other files of the folder were read, and break no rule: `echoing_model.py`, `frozen_model_calls.py`, `host_tools.py`, `ollama_models.py`, `python_home.py`, `shell_exclusions.py`, `tool_schemas.py` and `trigger_firings.py`. `tool_argument_suite.py` is as card 076 left it.

`pause_resume.py` sets `__qualname__` on its two bodies, because the committed frames of a resumed run hold the names the bodies had. The group `substrate-tests-and-scripts` owns those frames.

`test_typed_topology.py` is of that group. Two calls change here with the functions they call.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Three small helpers and the two calls of one, one concept.
