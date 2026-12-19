---
id: 010
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 010 — the topology and the embedded run use `recorded_kind`

## scope

`topology/definition.py` and `producer/embedded.py` call `recorded_kind` from `event/kinds.py`. Their own copies of the rule, `_wire_kind` and `_inner_kind`, go.

## prerequisites

- 009 (adds `recorded_kind`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/event/kinds.py`
- `src/substrate/topology/definition.py`
- `src/substrate/producer/embedded.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A Trigger, a Route, an external type and an export rule name the same kinds as before.
- The run records do not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/definition.py`
- `src/substrate/producer/embedded.py`

### Edits

**`src/substrate/topology/definition.py`**, line 15. Old:

```python
from ..event.kinds import RESERVED_PREFIX, is_reserved as _is_reserved
```

New:

```python
from ..event.kinds import RESERVED_PREFIX, is_reserved as _is_reserved, recorded_kind
```

**`src/substrate/topology/definition.py`**, line 159. Old:

```python
        reg.external_kinds = frozenset(_wire_kind(x) for x in self.external)
```

New:

```python
        reg.external_kinds = frozenset(recorded_kind(x) for x in self.external)
```

**`src/substrate/topology/definition.py`**, lines 173–179. Old:

```python
def _wire_kind(t: type) -> str:
    wk = getattr(t, "wire_kind", None)
    return wk if isinstance(wk, str) else t.__name__


def _subscribed_kinds(part: _Trigger[Any, Any] | _Route[Any, Any]) -> frozenset[str]:
    return frozenset(_wire_kind(event_type) for event_type in part._on_kinds)
```

New:

```python
def _subscribed_kinds(part: _Trigger[Any, Any] | _Route[Any, Any]) -> frozenset[str]:
    return frozenset(recorded_kind(event_type) for event_type in part._on_kinds)
```

**`src/substrate/producer/embedded.py`**, line 21. Old:

```python
from ..event.kinds import RUN_FINALISED, RUN_STARTED
```

New:

```python
from ..event.kinds import RUN_FINALISED, RUN_STARTED, recorded_kind
```

**`src/substrate/producer/embedded.py`**, lines 43–47. Old:

```python
def _inner_kind(inner: type) -> str:
    return str(getattr(inner, "wire_kind", inner.__name__))


def _to_rule(rule: type | ExportRule) -> ExportRule:
```

New:

```python
def _to_rule(rule: type | ExportRule) -> ExportRule:
```

**`src/substrate/producer/embedded.py`**, lines 62–64 before the edits above. Old:

```python
        rules: dict[str, ExportRule] = {
            _inner_kind(k): _to_rule(v) for k, v in self.exports.items()
        }
```

New:

```python
        rules: dict[str, ExportRule] = {
            recorded_kind(inner): _to_rule(rule) for inner, rule in self.exports.items()
        }
```

### Content assertions

- `sh -c '! git grep -nE "_wire_kind|_inner_kind" -- src/substrate'`
- `sh -c 'test "$(git grep -nF "getattr(event_type, \"wire_kind\"" -- src/substrate | wc -l)" -eq 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/definition.py src/substrate/producer/embedded.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/definition.py src/substrate/producer/embedded.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/producer tests/record/test_topology_manifest.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: both modules use the existing `recorded_kind`.

## done criteria

The rule for the kind an event type is recorded under is written once, in `event/kinds.py`.

## notes

`topology/definition.py` belongs to the group `run` and `producer/embedded.py` to the group `parts`; both groups quote the files as this card leaves them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
