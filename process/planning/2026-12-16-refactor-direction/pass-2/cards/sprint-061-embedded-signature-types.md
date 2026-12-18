# Sprint 061 — `embedded.py` names the types it takes

---
id: 061
status: pending
phase: 2
pass_kind: architecture
---

## scope

In `producer/embedded.py`, the default export rule is generic in the outer type, `Embedded.of` names the types `EmbeddedSubstrate` already declares for the same values, and the input an inner root is read from is an `object`. The checkable property: `ANN401` finds nothing in the file.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, section 7
- `src/substrate/producer/embedded.py`
- `tests/producer/test_composition.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- an input with no inner root still raises `InnerRootRequired` with the same message
- the exported events of an inner run are unchanged

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/embedded.py`

### Edits

Lines 35–40, old:

```python
def _default_transform(outer_type: type) -> Callable[[dict[str, Any]], Any]:

    def _t(inner_payload: dict[str, Any]) -> Any:
        return outer_type(**inner_payload) if inner_payload else outer_type()

    return _t
```

New:

```python
def _default_transform[Out](outer_type: type[Out]) -> Callable[[dict[str, Any]], Out]:

    def build_outer_event(inner_payload: dict[str, Any]) -> Out:
        return outer_type(**inner_payload)

    return build_outer_event
```

Lines 98–105, old:

```python
    def of(
        cls,
        topology: Any,
        emits: tuple[type[Out], ...],
        *,
        exports: Mapping[type, Any] | None = None,
        default_export: Any = None,
        inner_poll_ms: int = 5,
```

New:

```python
    def of(
        cls,
        topology: Registrable,
        emits: tuple[type[Out], ...],
        *,
        exports: Mapping[type, type | ExportRule] | None = None,
        default_export: type | ExportRule | None = None,
        inner_poll_ms: int = 5,
```

Line 139, old:

```python
    async def start(input: Any) -> AsyncIterator[Any]:
```

New:

```python
    async def start(input: object) -> AsyncIterator[Any]:
```

Line 203, old:

```python
def _inner_root_from_input(input: Any) -> Path:
```

New:

```python
def _inner_root_from_input(input: object) -> Path:
```

### Content assertions

- `grep -Fq "def _default_transform[Out](outer_type: type[Out])" src/substrate/producer/embedded.py` returns 0
- `grep -Fq "        topology: Registrable," src/substrate/producer/embedded.py` returns 0
- `grep -Fq "def _inner_root_from_input(input: object) -> Path:" src/substrate/producer/embedded.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/embedded.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/embedded.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/producer/embedded.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer/test_composition.py tests/topology/test_to_registration.py` returns 0

## rules

- 16: `topology: Registrable` and `exports: Mapping[type, type | ExportRule] | None` are the types `EmbeddedSubstrate` gives the same values.
- 16: `input: object` is narrowed by `isinstance` before it is read.
- 17: `build_outer_event` says what `_t` did.

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Every signature in the file names its type, and the checks return 0.

## notes

Form section 7: case 2 for `_default_transform`, case 1 for `Embedded.of`, case 4 for the input. The old transform called `outer_type()` for an empty payload; `outer_type(**{})` is the same call, so the branch goes. `_drain_translate` passes a dict always.

`_inner_root_from_input` changes only its signature. Its test for a callable `get` stays, because an author's own Struct that defines `get` passes it today. Pass 3 replaces this module.

`EmbeddedInput` is declared below `embedded_substrate` and stays there. The field `Embedded.substrate: Any` is not a finding and stays, as does the NOTE at the top of the file.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
