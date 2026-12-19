---
id: 310
status: pending
phase: 3
pass_kind: functional
---

# Sprint 310 — the start of a Producer without input encodes nothing again

## scope

The canonical form of the input `None` is worked out once, when `producer/start.py` is loaded, and every start without input uses it. Today each such start encodes and hashes `None` again. What a start records does not change.

## prerequisites

- 124 (creates `producer/start.py` and its test)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/producer/start.py`
- `src/substrate/encoding.py`, `SafeCanonical` and `try_canonical`
- `tests/producer/test_start.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A start without input records `resolved_input` `null` and the hash of `null`, and its body is given `None`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/start.py`

### Edits

**`src/substrate/producer/start.py`**, lines 20–24. Old:

```python
if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter


@dataclass(frozen=True)
```

New:

```python
if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter

_CANONICAL_NONE = try_canonical(None)


@dataclass(frozen=True)
```

**`src/substrate/producer/start.py`**, lines 60–61. Old:

```python
def _canonical_input(given: object) -> SafeCanonical:
    check_input(given)
```

New:

```python
def _canonical_input(given: object) -> SafeCanonical:
    if given is None:
        return _CANONICAL_NONE
    check_input(given)
```

### Content assertions

- `grep -q "_CANONICAL_NONE = try_canonical(None)" src/substrate/producer/start.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/start.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/start.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer tests/trigger tests/topology tests/test_structure.py` returns 0

## observation contract

### Expected runtime signals

- `substrate.TriggerFired` with `resolved_input` `null` and `input_sha256` equal to `content_hash(None)` (`tests/producer/test_start.py`, the first case of `test_a_start_records_its_input_and_gives_the_body_a_copy`).

## rules

- 7: the constant is in the module that uses it.
- 12: the form is made by `try_canonical`, as for any other input. `SafeCanonical` is frozen, so every start can share one.
- 14: the simple case returns first.

## done criteria

A start without input calls no encoder and no hash.

## notes

Found by the coverage review. Timed for this card: a start without input takes 3,043 ns today, 2,133 with the constant, and 2,512 in pass 2, which left the encoder out but hashed `None` each time. Most of what remains makes the ULID. A start with a small dict costs the same in both passes, about 4.5 µs.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
