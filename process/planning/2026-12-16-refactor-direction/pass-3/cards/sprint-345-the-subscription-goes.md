---
id: 345
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 345 — `Subscription` goes

## scope

The class `Subscription` goes from `event/event.py`. substrate-ui is then installed on this substrate and its tests of sessions, records and one-shot runs pass.

## prerequisites

- 331 to 344 (every use of it)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of `Subscription`
- `src/substrate/event/event.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `Event`, `ProducerRef` and `BlobRef` do not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/event/event.py`

### Edits

**`src/substrate/event/event.py`**, line 3. Old:

```python
"""The Event and the references it carries, and the deprecated Subscription of old Views."""
```

New:

```python
"""The Event and the references it carries."""
```

**`src/substrate/event/event.py`**, lines 23–43, to the end of the file. Old:

```python
class Event(Struct, frozen=True):
    seq: int
    kind: str
    schema: str
    producer: ProducerRef | None
    t: float
    payload: Any


class Subscription(Struct, frozen=True):
    kinds: frozenset[str] = frozenset()
    producers: frozenset[str] = frozenset()

    def is_empty(self) -> bool:
        return not self.kinds and not self.producers

    def matches(self, event: Event) -> bool:
        if event.kind in self.kinds:
            return True
        p = event.producer
        return p is not None and (p.kind in self.producers or p.instance in self.producers)
```

New:

```python
class Event(Struct, frozen=True):
    seq: int
    kind: str
    schema: str
    producer: ProducerRef | None
    t: float
    payload: Any
```

### Content assertions

- `sh -c '! git grep -nwE "Subscription|ViewShape" -- "*.py" docs/api.md ":(exclude)process"'`
- `sh -c '! git -C ../substrate-ui grep -nwE "Subscription|ViewShape" -- "*.py" ":(exclude)process" ":(exclude)_deprecated"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/event.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/event.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/event tests/view tests/record tests/topology tests/runtime tests/test_public_api.py tests/test_structure.py` returns 0

After the commit, from the root of `../substrate-ui`, where nothing is changed or committed:

- `bash scripts/install-local-substrate.sh` returns 0
- `uv run --project . python -m pytest tests/orchestration/session tests/orchestration/applications/test_one_shot_runs_report.py tests/test_server.py -q -p no:cacheprovider` returns 0

## observation contract

The tests of substrate-ui run sessions on the installed substrate.

## rules

- 11: a class nobody uses is deleted.

## done criteria

Neither repository has a `Subscription`. What a View, a Trigger or a Route listens to is its own `on`.

## notes

This is comment 7: "there is not concept of "subscription" in the Topology design". The field `subscription` of `TriggerManifest` in `event/lifecycle.py` stays. It is a list of kinds in the run record, which the plan keeps ("`TopologyManifest` and the Structs inside it stay"), and renaming it would break every committed record.

The specs under `docs/specs/` still name the class; pass 6 amends them ("technical §16: `Subscription`").

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract names what runs on the result.
- [x] One file, one concept.
