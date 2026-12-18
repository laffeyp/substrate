---
id: 101
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 101 — the registration of a Producer and a Route names its types

## scope

In `topology/definition.py`, building a Producer's body, checking an event schema and registering the Producer are three functions, the two wrappers name what they take and return, and the refusal message reads the reserved prefix from `event/kinds.py`. `ANN401` finds nothing in the file.

## prerequisites

- 098 (removes `_lower`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §5, §6, §7
- `src/substrate/topology/definition.py`
- `src/substrate/topology/registration.py`
- `src/substrate/producer/definition.py`
- `src/substrate/producer/embedded.py`
- `tests/topology/test_to_registration.py`
- `tests/producer/test_composition.py`, lines 272–311

## signal contract

### Emits

- none — behavior-preserving; the frames are those of today

### Consumes

- the files under `context_files`

### Invariants

- The same refusals, with the same text, in the same order: the body first, then the Producer's kind, then its schemas.
- A Producer's body is built once for each call of `to_registration`, and its name is the one `RunStarted` records.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/definition.py`

### Edits

**`src/substrate/topology/definition.py`**, lines 7–16. Old:

```python
from dataclasses import dataclass as _dc, field as _field, replace as _replace
from enum import Enum as _Enum
from typing import Any

import msgspec as _msgspec

from ..event import Subscription as _Subscription
from ..event.kinds import is_reserved as _is_reserved
from ..exceptions import RegistrationError
from ..producer.definition import Body as _Body, EmbeddedShape, Producer as _Producer
```

New:

```python
from collections.abc import AsyncIterable, Callable
from dataclasses import dataclass as _dc, field as _field, replace as _replace
from enum import Enum as _Enum
from typing import Any

import msgspec as _msgspec

from ..event import Event, Subscription as _Subscription
from ..event.kinds import RESERVED_PREFIX, is_reserved as _is_reserved
from ..exceptions import RegistrationError
from ..producer.definition import EmbeddedShape, Producer as _Producer
```

**`src/substrate/topology/definition.py`**, in `Topology.to_registration`. Old:

```python
                    r.into.wire_name,
                    _lower_transform(r.transform, r._on_kinds[0], r.into.of),
```

New:

```python
                    r.into.wire_name,
                    _lower_transform(r.transform, r._on_kinds[0]),
```

**`src/substrate/topology/definition.py`**, from `_fixed_factory` to the end of the file, lines 174–258 of the file at `2ffa17b3` without `_lower`, which card 098 removed. Old:

```python
def _fixed_factory(start: Any) -> Any:

    def _factory() -> Any:
        return start

    _factory.__qualname__ = getattr(start, "__qualname__", _factory.__qualname__)
    _factory.__name__ = getattr(start, "__name__", _factory.__name__)
    return _factory


def _producer_kind_reg(p: _Producer[Any, Any]) -> ProducerKindReg:
    export_map: dict[str, str] | None = None
    validate_factory = False
    if p.state is not None:
        try:
            body = p.state()
        except Exception as exc:  # noqa: BLE001 — author code can raise anything; Producer kinds that fail construction become a RegistrationError naming the kind
            raise RegistrationError(
                f'producer_kind "{p.kind}": its factory raised when built ({_describe_error(exc)}); a factory '
                "returns the Producer's start callable and must build without side effects"
            ) from exc

        def _factory(_b: _Body[Any, Any] = body) -> Any:
            return _b

        _factory.__qualname__ = getattr(body, "__qualname__", _factory.__qualname__)
        factory: Any = _factory
        validate_factory = True
    else:
        if isinstance(p, EmbeddedShape):
            export_map = dict(p.export_map)
            factory = _fixed_factory(p.start())
        else:
            factory = _fixed_factory(p.body)
    kind = str(p.kind)
    if _is_reserved(kind):
        raise RegistrationError(
            f'producer_kind "{kind}": Producer kinds MUST NOT use the reserved '
            f'"substrate." prefix (F-OBS-5).'
        )
    schema_map: dict[str, tuple[type, int]] = {}
    for s in p.emits:
        if not (isinstance(s, type) and issubclass(s, _msgspec.Struct)):
            raise RegistrationError(
                f'producer_kind "{kind}": schema {s!r} is not a msgspec Struct.'
            )
        if not getattr(s, "__struct_config__").frozen:
            raise RegistrationError(
                f'producer_kind "{kind}".schemas: {s.__name__} is not frozen.\n'
                f"  Producer event schemas must be declared with frozen=True so the\n"
                f"  runtime can enforce input immutability by construction (F-PROD-3)."
            )
        if _is_reserved(s.__name__):
            raise RegistrationError(
                f'producer_kind "{kind}": event kind "{s.__name__}" collides with the '
                f"reserved namespace."
            )
        schema_map[s.__name__] = (s, p.schema_version)
    if validate_factory:
        try:
            factory()
        except Exception as exc:  # noqa: BLE001 — author code can raise anything; Producer kinds that fail construction become a RegistrationError naming the kind
            raise RegistrationError(
                f'producer_kind "{kind}": its factory raised when built ({_describe_error(exc)}); a factory '
                "returns the Producer's start callable and must build without side effects"
            ) from exc
    return ProducerKindReg(
        kind, schema_map, factory, p.deterministic, p.author_version, export_map, p.budget
    )


def _lower_transform[E, S](f: Any, on: type[E], _slot_of: type[S]) -> Any:

    def call(event: Any) -> Any:
        return f(_msgspec.convert(event.payload, on))

    return call
```

New:

```python
def _fixed_factory[T](body: T) -> Callable[[], T]:

    def _factory() -> T:
        return body

    _factory.__qualname__ = getattr(body, "__qualname__", _factory.__qualname__)
    return _factory


def _build_body(producer: _Producer[Any, Any]) -> Callable[..., AsyncIterable[Any]]:
    if producer.state is not None:
        try:
            return producer.state()
        except Exception as exc:  # noqa: BLE001 — author code can raise anything; Producer kinds that fail construction become a RegistrationError naming the kind
            raise RegistrationError(
                f'producer_kind "{producer.kind}": its factory raised when built ({_describe_error(exc)}); a factory '
                "returns the Producer's start callable and must build without side effects"
            ) from exc
    if isinstance(producer, EmbeddedShape):
        return producer.start()
    return producer.body


def _export_map(producer: _Producer[Any, Any]) -> dict[str, str] | None:
    if producer.state is None and isinstance(producer, EmbeddedShape):
        return dict(producer.export_map)
    return None


def _refuse_unless_event_schema(kind: str, schema: type[Any]) -> None:
    if not (isinstance(schema, type) and issubclass(schema, _msgspec.Struct)):
        raise RegistrationError(
            f'producer_kind "{kind}": schema {schema!r} is not a msgspec Struct.'
        )
    if not schema.__struct_config__.frozen:
        raise RegistrationError(
            f'producer_kind "{kind}".schemas: {schema.__name__} is not frozen.\n'
            f"  Producer event schemas must be declared with frozen=True so the\n"
            f"  runtime can enforce input immutability by construction (F-PROD-3)."
        )
    if _is_reserved(schema.__name__):
        raise RegistrationError(
            f'producer_kind "{kind}": event kind "{schema.__name__}" collides with the '
            f"reserved namespace."
        )


def _producer_kind_reg(producer: _Producer[Any, Any]) -> ProducerKindReg:
    body = _build_body(producer)
    kind = str(producer.kind)
    if _is_reserved(kind):
        raise RegistrationError(
            f'producer_kind "{kind}": Producer kinds MUST NOT use the reserved '
            f'"{RESERVED_PREFIX}" prefix (F-OBS-5).'
        )
    for schema in producer.emits:
        _refuse_unless_event_schema(kind, schema)
    return ProducerKindReg(
        kind=kind,
        schemas={schema.__name__: (schema, producer.schema_version) for schema in producer.emits},
        factory=_fixed_factory(body),
        deterministic=producer.deterministic,
        author_version=producer.author_version,
        export_map=_export_map(producer),
        budget=producer.budget,
    )


def _lower_transform[E, S](transform: Callable[[E], S], on: type[E]) -> Callable[[Event], S]:

    def call(event: Event) -> S:
        return transform(_msgspec.convert(event.payload, on))

    return call
```

### Content assertions

- `sh -c '! grep -nF "\"substrate.\"" src/substrate/topology/definition.py'`
- `sh -c '! grep -n "validate_factory\|_slot_of\|_Body" src/substrate/topology/definition.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/topology` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/producer tests/route tests/runtime tests/cli/test_command_line.py tests/conformance/test_conformance.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the second call of the factory, which returned a body already built and could not raise, is gone with its `except`; so are the parameter `_slot_of` and the factory's `__name__`, which nothing read.
- 14: building, checking and registering are each a function, and a bad case raises first: `_build_body(producer)`, `_refuse_unless_event_schema(kind, schema)`.
- 16: the wrappers have their types, `-> Callable[[Event], S]`, and the prefix is read from its one home, `f'"{RESERVED_PREFIX}" prefix (F-OBS-5).'`.
- 19: author code is called in one place, inside the `except` that turns its error into a `RegistrationError`.

## done criteria

`ANN401` finds nothing in `topology/`, and the file writes the reserved prefix nowhere.

## notes

Form §7: `_fixed_factory` gives back what it was given, so it has a type parameter (case 2); so do the two sides of `_lower_transform` (cases 2 and 3). `_build_body` returns `Callable[..., AsyncIterable[Any]]` because it may return an author's `Body`, whose input is positional only, or what `EmbeddedShape.start` gives; `mypy` accepts a callable of any arguments for both and for the `ProducerShape` that `ProducerKindReg.factory` holds. It names no `ProducerShape`, so it holds before and after card 059 of `readers` makes that Protocol generic.

The name of the factory is the name of the body it returns; `RunStarted` records it as the Producer's fingerprint, and card 102 reads it there. A body without a `__qualname__`, an instance of a class with `__call__`, is recorded today as `_fixed_factory.<locals>._factory`, the name of this helper, and still is: the inner function keeps its name for that reason. If such a body comes from `state=`, the recorded helper name was `_producer_kind_reg.<locals>._factory` and is now the first one. Neither repository has a Producer with such a body.

`_Producer.emits` is typed `tuple[type[Out], ...]`, so the first check of `_refuse_unless_event_schema` guards callers that no type checker reads, as it did. The stub of msgspec gives a `Struct` class its `__struct_config__`, so `getattr` is not needed.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
