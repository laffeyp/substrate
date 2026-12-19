---
id: 077
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 077 — the Route drops `_on_kinds`

## scope

`route/route.py` loses the private `_on_kinds`, which nothing reads since card 068. A test in `tests/route/test_routes.py` covers the kinds a Route listens to.

## prerequisites

- 061 (creates `producer/producer.py`)
- 066 (adds `event_types` and `kinds`)
- 068, 073 (remove the last readers)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/route/route.py`
- `tests/route/test_routes.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The id of a Route does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/route/route.py`
- `tests/route/test_routes.py`

### Edits

**`src/substrate/route/route.py`**, in `Route`, as card 066 leaves the file. Old:

```python
        return frozenset(recorded_kind(event_type) for event_type in self.event_types)

    @property
    def _on_kinds(self) -> tuple[type[Any], ...]:
        return self.event_types

    @property
    def id(self) -> RouteId:
```

New:

```python
        return frozenset(recorded_kind(event_type) for event_type in self.event_types)

    @property
    def id(self) -> RouteId:
```

**`tests/route/test_routes.py`**, line 3. Old:

```python
"""Tests that a Trigger reads a Route value in the same cycle, and that a bad input is recorded."""
```

New:

```python
"""Tests the kinds a Route listens to, its value read in the same cycle, and a bad input."""
```

**`tests/route/test_routes.py`**, line 16. Old:

```python
from substrate.producer.definition import Producer
```

New:

```python
from substrate.producer.producer import Producer
```

**`tests/route/test_routes.py`**, lines 9–10. Old:

```python
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
```

New:

```python
from substrate.event.lifecycle import ProducerFailed
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
```

**`tests/route/test_routes.py`**, lines 97–105 before the edit above, the end of the file. Old:

```python
async def test_unsealable_input_becomes_input_build_failed(tmp_path):
    await Runtime(tmp_path / "r").run(_unsealable_topo)
    assert_event(tmp_path / "r", "substrate.InputBuildFailed", trigger_id="bad-build")
    started = [
        e
        for e in read_record(tmp_path / "r")
        if e["kind"] == "substrate.ProducerStarted" and e["payload"]["producer"]["kind"] == "echo"
    ]
    assert started == []
```

New:

```python
async def test_unsealable_input_becomes_input_build_failed(tmp_path):
    await Runtime(tmp_path / "r").run(_unsealable_topo)
    assert_event(tmp_path / "r", "substrate.InputBuildFailed", trigger_id="bad-build")
    started = [
        e
        for e in read_record(tmp_path / "r")
        if e["kind"] == "substrate.ProducerStarted" and e["payload"]["producer"]["kind"] == "echo"
    ]
    assert started == []


def test_a_route_listens_to_the_recorded_kinds_of_its_event_types():
    route = Route(on=(CountReached, ProducerFailed), into=_last_n, transform=lambda event: 0)

    assert route.kinds == {"CountReached", "substrate.ProducerFailed"}
```

### Content assertions

- `sh -c '! git grep -n "_on_kinds" -- src tests research scripts'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/route/route.py tests/route/test_routes.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/route/route.py tests/route/test_routes.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/route tests/topology tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: code nobody uses is deleted.
- 21: the test declares a Route and reads what it listens to.

## done criteria

No file names `_on_kinds`.

## notes

`route/route.py` already has the name of what it holds, and its face needs no change.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
