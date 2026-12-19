---
id: 063
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 063 — a Producer gives the body of a run and its export map

## scope

`Producer` gains `body_for_run()`, the body one run drives, and `export_map`, the kinds it exports from an inner run, which is `None` for a plain Producer. `Embedded` answers both from the inner run it carries, and `producer/embedded.py` raises the two renamed errors. With this the Topology can ask any Producer and needs no `EmbeddedShape`.

## prerequisites

- 010 (changes `producer/embedded.py`)
- 061 (creates `producer/producer.py`)
- 062 (renames the errors)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/producer/producer.py`
- `src/substrate/producer/embedded.py`
- `src/substrate/producer/exceptions.py`
- `src/substrate/topology/definition.py`, `_build_body` and `_export_map`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `substrate.producer.embedded.EmbeddedRunFailed` and `.InnerRootRequired` keep working.
- `isinstance(producer, EmbeddedShape)` stays false for a plain Producer, which has no `start`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/producer.py`
- `src/substrate/producer/embedded.py`

### Edits

**`src/substrate/producer/producer.py`**, the last line of the file, as card 061 leaves it. Old:

```python
        return ProducerKind(base if self.namespace is None else f"{self.namespace}-{base}")
```

New:

```python
        return ProducerKind(base if self.namespace is None else f"{self.namespace}-{base}")

    @property
    def export_map(self) -> dict[str, str] | None:
        return None

    def body_for_run(self) -> Body[In, Out]:
        return self.body if self.state is None else self.state()
```

**`src/substrate/producer/embedded.py`**, lines 26–30. Old:

```python
from .definition import Producer
from .exceptions import (
    EmbeddedRunFailed as EmbeddedRunFailed,
    InnerRootRequired as InnerRootRequired,
)
```

New:

```python
from .exceptions import (
    EmbeddedRunFailed as EmbeddedRunFailed,
    EmbeddedRunFailedError,
    InnerRootRequired as InnerRootRequired,
    InnerRootRequiredError,
)
from .producer import Body, Producer
```

**`src/substrate/producer/embedded.py`**, in `Embedded`, lines 89–91 as card 010 leaves the file. Old:

```python
    def start(self) -> Callable[[Any], AsyncIterator[Any]]:
        start: Callable[[Any], AsyncIterator[Any]] = self.substrate.start()
        return start
```

New:

```python
    def start(self) -> Callable[[Any], AsyncIterator[Any]]:
        start: Callable[[Any], AsyncIterator[Any]] = self.substrate.start()
        return start

    def body_for_run(self) -> Body[In, Out]:
        return self.start()
```

**`src/substrate/producer/embedded.py`**, line 180 as card 010 leaves the file. Old:

```python
            raise EmbeddedRunFailed(
```

New:

```python
            raise EmbeddedRunFailedError(
```

**`src/substrate/producer/embedded.py`**, lines 199–209 as card 010 leaves the file, the end of the file. Old:

```python
def _inner_root_from_input(input: object) -> Path:
    if isinstance(input, EmbeddedInput):
        if input.inner_root:
            return Path(input.inner_root)
        raise InnerRootRequired(_INNER_ROOT_MESSAGE)
    get = getattr(input, "get", None)
    if callable(get):
        root = get("inner_root")
        if root:
            return Path(root)
    raise InnerRootRequired(_INNER_ROOT_MESSAGE)
```

New:

```python
def _inner_root_from_input(input: object) -> Path:
    if isinstance(input, EmbeddedInput):
        if input.inner_root:
            return Path(input.inner_root)
        raise InnerRootRequiredError(_INNER_ROOT_MESSAGE)
    get = getattr(input, "get", None)
    if callable(get):
        root = get("inner_root")
        if root:
            return Path(root)
    raise InnerRootRequiredError(_INNER_ROOT_MESSAGE)
```

### Content assertions

- `sh -c '! grep -nE "raise (EmbeddedRunFailed|InnerRootRequired)\(" src/substrate/producer/embedded.py'`
- `sh -c 'test "$(grep -c "def body_for_run(self) -> Body\[In, Out\]:" src/substrate/producer/producer.py)" -eq 1'`
- `sh -c 'test "$(grep -c "def body_for_run(self) -> Body\[In, Out\]:" src/substrate/producer/embedded.py)" -eq 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/producer.py src/substrate/producer/embedded.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/producer.py src/substrate/producer/embedded.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer tests/topology tests/test_structure.py` returns 0

## observation contract

None; no run calls the two new members until card 068.

## rules

- 11: how a Producer comes by its body is the Producer's knowledge; the Topology asks for it.
- 13: a method the subclass answers takes the place of a test on the type.
- 17: the name says which body: the one of a run, built by `state` when the Producer has one.

## done criteria

Every Producer answers `body_for_run()` and `export_map`, and `embedded.py` raises the renamed errors.

## notes

The rest of `embedded.py` stays as it is, its `NOTE` included: the plan replaces it with a Topology run inside a Producer, which needs `Topology.run()` from the group `run`. `Budget` still comes from `topology.registration` there; that import goes with the file's `Registrable`, which the same module defines and the same group removes.

The edits add lines, so every line number is the one before this card's own edits.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
