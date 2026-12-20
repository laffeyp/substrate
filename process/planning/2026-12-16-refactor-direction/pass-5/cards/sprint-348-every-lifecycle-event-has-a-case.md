---
id: 348
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 348 — every lifecycle event has a case

## scope

`tests/runtime/test_lifecycle_structs.py` asks that each kind of lifecycle event has a case, prints nothing, and tests an absent input, a null input and a defaulted one by themselves.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/runtime/test_lifecycle_structs.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- `_CASES` does not change, and no assertion goes.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_lifecycle_structs.py`

### Edits

Old:

```python
def test_twelve_byte_equalities_shown(capsys: pytest.CaptureFixture[str]) -> None:
    by_kind: dict[str, tuple[str, dict[str, object], msgspec.Struct]] = {}
    for label, wire_kind, today_dict, struct in _CASES:
        by_kind.setdefault(wire_kind, (label, today_dict, struct))
    assert set(by_kind) == set(LIFECYCLE_KINDS), "every lifecycle kind must have a case"
    assert len(by_kind) == 12
    for kind in LIFECYCLE_KINDS:
        label, today_dict, struct = by_kind[kind]
        equal = canonical_bytes(struct) == canonical_bytes(today_dict)
        print(f"{'OK ' if equal else 'XX '}{kind:<40} [{label}]")
        assert equal
```

New:

```python
def test_every_lifecycle_kind_has_a_case() -> None:
    kinds_with_a_case = {wire_kind for _, wire_kind, _, _ in _CASES}

    assert kinds_with_a_case == set(LIFECYCLE_KINDS)
    assert len(kinds_with_a_case) == 12
```

Old:

```python
def test_unset_keeps_resolved_input_as_the_record_has_it() -> None:
    absent_dict = {
        "trigger_id": "t",
        "firing_key": None,
        "factory": "f",
        "instance": "01JX",
        "input_blob": _BLOB,
        "input_sha256": _HASH,
    }
    absent_struct = lifecycle.TriggerFired(
        trigger_id="t",
        firing_key=None,
        factory="f",
        instance="01JX",
        input_blob=_BLOB,
        input_sha256=_HASH,
    )
    assert b"resolved_input" not in canonical_bytes(absent_struct)
    assert canonical_bytes(absent_struct) == canonical_bytes(absent_dict)

    null_dict = {
        "trigger_id": "t",
        "firing_key": None,
        "factory": "f",
        "instance": "01JX",
        "resolved_input": None,
        "input_sha256": _HASH,
    }
    null_struct = lifecycle.TriggerFired(
        trigger_id="t",
        firing_key=None,
        factory="f",
        instance="01JX",
        resolved_input=None,
        input_sha256=_HASH,
    )
    assert b"resolved_input" in canonical_bytes(null_struct)
    assert canonical_bytes(null_struct) == canonical_bytes(null_dict)

    class _TriggerFiredNoneDefault(msgspec.Struct, frozen=True, omit_defaults=True):
        trigger_id: str
        firing_key: object
        factory: str
        instance: str
        input_sha256: str
        resolved_input: object = None

    none_default = _TriggerFiredNoneDefault(
        trigger_id="t",
        firing_key=None,
        factory="f",
        instance="01JX",
        resolved_input=None,
        input_sha256=_HASH,
    )
    assert b"resolved_input" not in canonical_bytes(none_default)
    assert canonical_bytes(none_default) != canonical_bytes(null_dict)
```

New:

```python
_FIRED = {
    "trigger_id": "t",
    "firing_key": None,
    "factory": "f",
    "instance": "01JX",
    "input_sha256": _HASH,
}


def test_an_input_kept_as_a_blob_leaves_no_resolved_input() -> None:
    fired = lifecycle.TriggerFired(**_FIRED, input_blob=_BLOB)  # type: ignore[arg-type]

    assert b"resolved_input" not in canonical_bytes(fired)
    assert canonical_bytes(fired) == canonical_bytes({**_FIRED, "input_blob": _BLOB})


def test_a_null_input_is_recorded_as_null() -> None:
    fired = lifecycle.TriggerFired(**_FIRED, resolved_input=None)  # type: ignore[arg-type]

    assert b"resolved_input" in canonical_bytes(fired)
    assert canonical_bytes(fired) == canonical_bytes({**_FIRED, "resolved_input": None})


class _TriggerFiredNoneDefault(msgspec.Struct, frozen=True, omit_defaults=True):
    trigger_id: str
    firing_key: object
    factory: str
    instance: str
    input_sha256: str
    resolved_input: object = None


def test_a_default_of_none_would_lose_a_null_input() -> None:
    fired = _TriggerFiredNoneDefault(**_FIRED, resolved_input=None)  # type: ignore[arg-type]

    assert b"resolved_input" not in canonical_bytes(fired)
    assert canonical_bytes(fired) != canonical_bytes({**_FIRED, "resolved_input": None})
```

### Content assertions

- `sh -c '! grep -n "print(\|capsys" tests/runtime/test_lifecycle_structs.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_lifecycle_structs.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/runtime/test_lifecycle_structs.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_lifecycle_structs.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_lifecycle_structs.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 21: one behavior in each test, named for it.
- 16: the five fields that three firings share are written once.

## done criteria

A lifecycle kind with no case fails one test, and a case whose bytes differ fails the one named for it.

## notes

The twelve equalities that the first test printed and asserted are twelve of the cases of `test_struct_encodes_byte_identical_to_dict`, which compares the same bytes for every entry of `_CASES`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
