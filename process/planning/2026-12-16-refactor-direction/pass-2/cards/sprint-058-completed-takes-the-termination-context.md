# Sprint 058 — `completed` gives a condition over `TermContext`

---
id: 058
status: pending
phase: 2
pass_kind: architecture
---

## scope

`completed` in `predicate/definition.py` returns `Callable[[TermContext], bool]`, and its condition reads the Event's own fields without `getattr`. The checkable property: `ANN401` finds nothing in the file and it calls no `getattr`.

## prerequisites

- 057, which types `TermContext.event` as `Event | None`

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, section 7
- `src/substrate/predicate/definition.py`
- `src/substrate/termination/policy.py`
- `src/substrate/termination/recipes.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the condition is true for a `substrate.ProducerCompleted` event of the named Producer and false for every other event and for `None`
- `substrate.predicate.definition` still imports alone and first, as `test_trigger_import_orders_and_exports` requires

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/predicate/definition.py`

### Edits

Lines 12–14, old:

```python
if TYPE_CHECKING:
    from ..producer.definition import Producer
    from ..trigger.context import Ctx
```

New:

```python
if TYPE_CHECKING:
    from ..producer.definition import Producer
    from ..termination.policy import TermContext
    from ..trigger.context import Ctx
```

Lines 25–35, old:

```python
def completed(p: "Producer[Any, Any]") -> Callable[[Any], bool]:

    def when(c: Any) -> bool:
        return (
            c.event is not None
            and getattr(c.event, "kind", "") == PRODUCER_COMPLETED
            and isinstance(getattr(c.event, "payload", None), dict)
            and c.event.payload.get("producer", {}).get("kind") == p.kind
        )

    return when
```

New:

```python
def completed(p: "Producer[Any, Any]") -> Callable[[TermContext], bool]:

    def when(context: TermContext) -> bool:
        event = context.event
        return (
            event is not None
            and event.kind == PRODUCER_COMPLETED
            and isinstance(event.payload, dict)
            and event.payload.get("producer", {}).get("kind") == p.kind
        )

    return when
```

### Content assertions

- `grep -Fq "Callable[[TermContext], bool]:" src/substrate/predicate/definition.py` returns 0
- `sh -c '! grep -q "getattr" src/substrate/predicate/definition.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/predicate/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/predicate/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/predicate/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_typed_topology.py tests/record/test_record_comparator.py tests/record/test_record_read_model.py tests/examples/spec_references` returns 0

## rules

- 16: `context: TermContext` gives the condition its real type, so `event.kind` and `event.payload` are checked reads.
- 17: `context` and `event` say what the values are; `c` did not.

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`completed` names the context it reads, and the checks return 0.

## notes

Form section 7, case 1: the type is known. Every call of `completed` in `src`, `tests` and `docs/adding-a-topology.md` is an argument of `cancel_all_others`, which takes `Callable[[TermContext], bool]`. The import sits under `TYPE_CHECKING` beside the two that are there, because it serves annotations only and the module must import alone. The NOTE in the file stays; no section of the form removes it. Card 063 corrects the signature in `docs/api.md`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
