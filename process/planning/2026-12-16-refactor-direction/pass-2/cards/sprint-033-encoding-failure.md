---
id: 033
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 033 — the encoding has its own reason

## scope

`encoding.py` defines `EncodingFailure`, the type of `SafeCanonical.reason`, and no longer defines `InvalidReason`. The ingestion tests check each of its two members.

## prerequisites

- 003, 004, 007, 019 (take every import of `InvalidReason` from `encoding.py` away)
- 009 (changes `encoding.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §3
- `src/substrate/encoding.py`
- `src/substrate/runtime/payload_resolution.py`
- `tests/runtime/test_robustness_ingestion.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The recorded reasons and the error messages hold the strings they hold today, `"unknown_kind"` and `"non_canonical_value"`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/encoding.py`
- `tests/runtime/test_robustness_ingestion.py`

### Edits

**`src/substrate/encoding.py`**, after `CanonicalValue`, as card 009 leaves it. Old:

```python
class InvalidReason(StrEnum):
    UNKNOWN_KIND = "unknown_kind"
    SCHEMA_VIOLATION = "schema_violation"
    NON_CANONICAL_VALUE = "non_canonical_value"
```

New:

```python
class EncodingFailure(StrEnum):
    NOT_ENCODABLE = "unknown_kind"
    NOT_CANONICAL = "non_canonical_value"
```

**`src/substrate/encoding.py`**, in `SafeCanonical`. Old:

```python
    reason: InvalidReason | None = None
```

New:

```python
    reason: EncodingFailure | None = None
```

**`src/substrate/encoding.py`**, in `try_canonical`. Old:

```python
        return SafeCanonical(ok=False, reason=InvalidReason.UNKNOWN_KIND, raw=repr(exc))
    try:
        _check(builtins)
    except NonCanonicalValueError as exc:
        return SafeCanonical(
            ok=False,
            reason=InvalidReason.NON_CANONICAL_VALUE,
```

New:

```python
        return SafeCanonical(ok=False, reason=EncodingFailure.NOT_ENCODABLE, raw=repr(exc))
    try:
        _check(builtins)
    except NonCanonicalValueError as exc:
        return SafeCanonical(
            ok=False,
            reason=EncodingFailure.NOT_CANONICAL,
```

**`src/substrate/encoding.py`**, later in `try_canonical`. Old:

```python
        return SafeCanonical(
            ok=False,
            reason=InvalidReason.NON_CANONICAL_VALUE,
            raw=_stringify_non_canonical(builtins),
        )
```

New:

```python
        return SafeCanonical(
            ok=False,
            reason=EncodingFailure.NOT_CANONICAL,
            raw=_stringify_non_canonical(builtins),
        )
```

**`tests/runtime/test_robustness_ingestion.py`**, line 8. Old:

```python
from substrate.encoding import safe_raw, try_canonical
```

New:

```python
from substrate.encoding import EncodingFailure, safe_raw, try_canonical
```

**`tests/runtime/test_robustness_ingestion.py`**, lines 29–42. Old:

```python
def test_try_canonical_out_of_range_int_is_not_ok():
    sc = try_canonical({"big": 2**60})
    assert not sc.ok
    assert sc.reason == "non_canonical_value"
    assert sc.at_path == "$.big"
    assert isinstance(sc.raw["big"], str)
    assert try_canonical(sc.raw).ok


def test_try_canonical_nonfinite_float_is_not_ok():
    sc = try_canonical({"x": math.inf})
    assert not sc.ok
    assert sc.reason == "non_canonical_value"
    assert try_canonical(sc.raw).ok
```

New:

```python
def test_try_canonical_out_of_range_int_is_not_ok():
    sc = try_canonical({"big": 2**60})
    assert not sc.ok
    assert sc.reason is EncodingFailure.NOT_CANONICAL
    assert sc.at_path == "$.big"
    assert isinstance(sc.raw["big"], str)
    assert try_canonical(sc.raw).ok


def test_try_canonical_nonfinite_float_is_not_ok():
    sc = try_canonical({"x": math.inf})
    assert not sc.ok
    assert sc.reason is EncodingFailure.NOT_CANONICAL
    assert try_canonical(sc.raw).ok


def test_try_canonical_of_a_value_msgspec_cannot_encode_is_not_ok():
    sc = try_canonical(object())
    assert not sc.ok
    assert sc.reason is EncodingFailure.NOT_ENCODABLE
    assert try_canonical(sc.raw).ok


def test_an_encoding_failure_reads_as_the_string_a_record_holds():
    assert [str(failure) for failure in EncodingFailure] == ["unknown_kind", "non_canonical_value"]
```

### Content assertions

- `sh -c '! git grep -n "InvalidReason" -- src/substrate/encoding.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/encoding.py tests/runtime/test_robustness_ingestion.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/encoding.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/encoding.py tests/runtime/test_robustness_ingestion.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_encoding.py tests/runtime/test_robustness_ingestion.py tests/runtime/test_external_event.py tests/conformance/test_conformance.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the encoding knows why a value has no canonical form and nothing about Producers' events.
- 16: the two reasons it can give are its own enum, `class EncodingFailure(StrEnum)`.
- 21: each test names a behavior and reads the public result, `assert sc.reason is EncodingFailure.NOT_ENCODABLE`.

## done criteria

`encoding.py` names no reason that belongs to an event, and the file is finished.

## notes

`payload_resolution._resolve_emission` makes the event's reason with `InvalidReason(canonical.reason.value)`, which card 019 wrote; both members' values are values of `InvalidReason`. The messages of `external_event.py`, `producer_input.py` and `run_finalisation.py` format the reason in an f-string, which for a `StrEnum` gives its value.

`msgspec.to_builtins(object())` raises `TypeError`, "Encoding objects of type object is unsupported", which `try_canonical` turns into the first failure with the error's `repr` as `raw`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
