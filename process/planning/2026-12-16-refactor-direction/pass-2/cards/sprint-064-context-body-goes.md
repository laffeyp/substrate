# Sprint 064 — `ContextBody` goes

---
id: 064
status: pending
phase: 2
pass_kind: architecture
---

## scope

Delete the Protocol `ContextBody` from `producer/definition.py` and from the face of `producer/`. Nothing uses it. The checkable property: no file under `src/`, `tests/`, `research/` or `scripts/` names `ContextBody`, and `ANN401` finds nothing in `producer/definition.py`.

## prerequisites

- 059, which changes the lines after the class

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, section 7
- `src/substrate/producer/definition.py`
- `src/substrate/producer/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- every name in `substrate.__all__` stays; `ContextBody` is not one of them
- every Producer runs as it does today

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/definition.py`
- `src/substrate/producer/__init__.py`

### Edits

`src/substrate/producer/definition.py`, lines 21–31 as card 059 leaves them, old:

```python
class Body[In, Out](Protocol):
    def __call__(self, input: In, /) -> AsyncIterator[Out]: ...


class ContextBody[In, Out](Protocol):
    def __call__(self, input: In, run: Any, /) -> AsyncIterator[Out]: ...


@runtime_checkable
class ProducerShape[In](Protocol):
    def __call__(self, input: In) -> AsyncIterable[Event]: ...
```

New:

```python
class Body[In, Out](Protocol):
    def __call__(self, input: In, /) -> AsyncIterator[Out]: ...


@runtime_checkable
class ProducerShape[In](Protocol):
    def __call__(self, input: In) -> AsyncIterable[Event]: ...
```

`src/substrate/producer/__init__.py`, lines 5–8, old:

```python
from .definition import (
    Body,
    ContextBody,
    EmbeddedShape,
```

New:

```python
from .definition import (
    Body,
    EmbeddedShape,
```

`src/substrate/producer/__init__.py`, lines 15–19, old:

```python
__all__ = [
    "Producer",
    "Body",
    "ContextBody",
    "EmbeddedShape",
```

New:

```python
__all__ = [
    "Producer",
    "Body",
    "EmbeddedShape",
```

### Content assertions

- `sh -c '! git grep -qw ContextBody -- src tests research scripts'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/definition.py src/substrate/producer/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/definition.py src/substrate/producer/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/producer/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer tests/test_structure.py tests/test_public_api.py` returns 0

## rules

- 5: `__all__` in `producer/__init__.py` lists the names the package still has.
- 11: the class had no user in this repository or in substrate-ui, and code nobody uses is deleted.

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`ContextBody` is gone from the code, and the checks return 0.

## notes

Form section 7. `definition.py` still uses `Any`, `AsyncIterator` and `Protocol`, so its imports stay. No test names the class, and neither does `docs/api.md`. Four other places in this repository still do, and this card changes none of them: technical spec draft 6, lines 870 and 874, and product spec draft 8, line 353, which are for pass 6; `process/WORKING_AGREEMENT.md:61`, a registry row that card 108 corrects; and the definition of Body in `process/signals/0.8.json:214`, which is reported to the supervisor. Sprint records, the BLACKBOARD, earlier vocabulary versions and archives are history and stay.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
