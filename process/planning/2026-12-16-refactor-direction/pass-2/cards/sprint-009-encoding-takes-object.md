---
id: 009
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 009 — the canonical encoding names its types

## scope

In `encoding.py` a function that accepts any value takes `object`, and one that returns the plain form of a value returns `CanonicalValue`, a named type. No signature in the file holds `Any`.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §7
- `docs/specs/technical_spec/draft6.md`, §4.2, the type whitelist
- `src/substrate/encoding.py`
- `src/substrate/record/framing.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No body changes but for one local annotation in two functions.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/encoding.py`
- `src/substrate/record/framing.py`

### Edits

**`src/substrate/encoding.py`**, lines 17–18. Old:

```python
JSON_SAFE_INT_MAX = 2**53 - 1
JSON_SAFE_INT_MIN = -(2**53 - 1)
```

New:

```python
JSON_SAFE_INT_MAX = 2**53 - 1
JSON_SAFE_INT_MIN = -(2**53 - 1)

type CanonicalValue = (
    None
    | bool
    | int
    | float
    | str
    | list[CanonicalValue]
    | tuple[CanonicalValue, ...]
    | dict[str, CanonicalValue]
)
```

**`src/substrate/encoding.py`**, line 27 before the edit above. Old:

```python
def _check(node: Any, path: str = "$") -> None:
```

New:

```python
def _check(node: object, path: str = "$") -> None:
```

**`src/substrate/encoding.py`**, lines 57–64. Old:

```python
def to_canonical_builtins(obj: Any) -> Any:
    builtins = msgspec.to_builtins(obj)
    _check(builtins)
    return builtins


def canonical_bytes(obj: Any) -> bytes:
    return rfc8785.dumps(to_canonical_builtins(obj))
```

New:

```python
def to_canonical_builtins(obj: object) -> CanonicalValue:
    builtins: CanonicalValue = msgspec.to_builtins(obj)
    _check(builtins)
    return builtins


def canonical_bytes(obj: object) -> bytes:
    return rfc8785.dumps(to_canonical_builtins(obj))
```

**`src/substrate/encoding.py`**, line 71. Old:

```python
def content_hash(obj: Any) -> str:
```

New:

```python
def content_hash(obj: object) -> str:
```

**`src/substrate/encoding.py`**, line 87. Old:

```python
def safe_raw(obj: Any) -> Any:
```

New:

```python
def safe_raw(obj: object) -> CanonicalValue:
```

**`src/substrate/encoding.py`**, line 95. Old:

```python
def _stringify_non_canonical(node: Any) -> Any:
```

New:

```python
def _stringify_non_canonical(node: object) -> CanonicalValue:
```

**`src/substrate/encoding.py`**, line 116. Old:

```python
def try_canonical(obj: Any) -> SafeCanonical:
```

New:

```python
def try_canonical(obj: object) -> SafeCanonical:
```

**`src/substrate/record/framing.py`**, line 9. Old:

```python
from typing import Any
```

New:

```python
from typing import Any, cast
```

**`src/substrate/record/framing.py`**, line 13. Old:

```python
from ..encoding import to_canonical_builtins
```

New:

```python
from ..encoding import CanonicalValue, to_canonical_builtins
```

**`src/substrate/record/framing.py`**, line 27. Old:

```python
    builtins = to_canonical_builtins(envelope)
```

New:

```python
    builtins = cast("dict[str, CanonicalValue]", to_canonical_builtins(envelope))
```

### Content assertions

- `grep -q "^type CanonicalValue = ($" src/substrate/encoding.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/encoding.py src/substrate/record/framing.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/encoding.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/encoding.py src/substrate/record/framing.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_encoding.py tests/runtime/test_robustness_ingestion.py tests/record/test_framing.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the type is written with the language's own `type` statement, as `predicate/definition.py` writes `type Predicate[E]`.
- 16: the plain form has a real type, `def to_canonical_builtins(obj: object) -> CanonicalValue:`.
- 17: the name is the one the specification's whitelist describes, the values a canonical form may hold.

## done criteria

`ANN401` finds nothing in `encoding.py`.

## notes

The form's §7 takes the first answer that is true: the type of the result is known, because `_check` refuses everything outside the whitelist, so it is named; the arguments are any value at all, so they are `object`. `rfc8785.dumps` takes its own `_Value`, the same scalars with `Sequence` and `Mapping[str, …]` (`rfc8785/_impl.py`), which a `CanonicalValue` fits. `msgspec.to_builtins` is declared to return `Any`, so the local annotation is what keeps `mypy`'s `warn_return_any` quiet. The fields `SafeCanonical.builtins` and `SafeCanonical.raw` keep `Any`: a field is not a finding. `SafeCanonical.reason` and `InvalidReason` change in card 033.

`frame` in `record/framing.py` is the one caller that reads the result as a mapping: it loops over the keys, which `mypy` refuses on the union. The plain form of an envelope is a dict, so the `cast` states that type; it is not a cast to `Any`. Card 012 rewrites the function.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
