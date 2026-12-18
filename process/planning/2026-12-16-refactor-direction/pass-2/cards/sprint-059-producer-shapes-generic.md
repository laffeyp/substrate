# Sprint 059 — `ProducerShape` is generic in what it takes

---
id: 059
status: pending
phase: 2
pass_kind: architecture
---

## scope

In `producer/definition.py`, `ProducerShape` becomes generic in its input. `ProducerKindReg.factory` in `topology/registration.py` names the parameter, as `mypy --strict` requires of a generic type. The checkable property: `ProducerShape` takes `In`, and each of its three uses in `src` names the parameter.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, section 7
- `src/substrate/producer/definition.py`
- `src/substrate/topology/registration.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `isinstance(p, EmbeddedShape)` in `topology/definition.py` answers as it does today
- every Producer runs as it does today

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/definition.py`
- `src/substrate/topology/registration.py`

### Edits

`src/substrate/producer/definition.py`, lines 29–42, old:

```python
@runtime_checkable
class ProducerShape(Protocol):
    def __call__(self, input: Any) -> AsyncIterable[Event]: ...


ProducerFactory = Callable[[], ProducerShape]


@runtime_checkable
class EmbeddedShape(Protocol):
    @property
    def export_map(self) -> dict[str, str]: ...

    def start(self) -> ProducerShape: ...
```

New:

```python
@runtime_checkable
class ProducerShape[In](Protocol):
    def __call__(self, input: In) -> AsyncIterable[Event]: ...


ProducerFactory = Callable[[], ProducerShape[Any]]


@runtime_checkable
class EmbeddedShape(Protocol):
    @property
    def export_map(self) -> dict[str, str]: ...

    def start(self) -> ProducerShape[Any]: ...
```

`src/substrate/topology/registration.py`, line 36, old:

```python
    factory: Callable[[], ProducerShape]
```

New:

```python
    factory: Callable[[], ProducerShape[Any]]
```

### Content assertions

- `grep -Fq "class ProducerShape[In](Protocol):" src/substrate/producer/definition.py` returns 0
- `grep -Fq "ProducerFactory = Callable[[], ProducerShape[Any]]" src/substrate/producer/definition.py` returns 0
- `grep -Fq "factory: Callable[[], ProducerShape[Any]]" src/substrate/topology/registration.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/definition.py src/substrate/topology/registration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/definition.py src/substrate/topology/registration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer tests/topology/test_to_registration.py` returns 0

## rules

- 13: `class ProducerShape[In](Protocol)` is the Protocol form `Body[In, Out]` in the same file already has.
- 16: `input: In` carries the type of the author's own function.

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The Protocol is generic, the three uses name the parameter, and the checks return 0.

## notes

Form section 7, case 3. The runtime drives Producers of every input type from one table, so the uses say `ProducerShape[Any]`; `Any` as a type argument is not a finding. `topology/registration.py` belongs to `context`. This card changes line 36 of it because the generic type and its use must change in one commit, and `context` leaves that line alone.

`ContextBody`, in the same file, holds the other finding. Card 064 deletes the class, and runs `ANN401` on the file. `ProducerShape` still says it yields `Event`, though a body yields application Structs: that is not a finding of section 7 and is reported.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
