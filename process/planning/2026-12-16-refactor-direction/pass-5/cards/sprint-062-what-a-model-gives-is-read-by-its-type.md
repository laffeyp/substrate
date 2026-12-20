---
id: 062
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 062 — what a model gives is read by its type

## scope

The four helpers of `src/substrate_tools/utils.py` say in their signatures what they take, with no `Any`, and `tests/substrate_tools/test_utils.py` tests each.

## prerequisites

- 061 (moves the module)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_tools/utils.py`
- `src/substrate/utils.py`, `describe_error`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each helper takes every value it takes today and gives the same answer, and each refusal has the same type and text.

## artifact contract

### Files created

- `tests/substrate_tools/test_utils.py`

### Files modified

- `src/substrate_tools/utils.py`

### Edits

**`src/substrate_tools/utils.py`**, from line 5 to the end. Old: the module at `de6c351f`, which card 061 does not change. New:

```python
from __future__ import annotations

from pathlib import Path
from typing import SupportsInt

from msgspec import UNSET, UnsetType


def positive_integer(value: str | SupportsInt | None, name: str, default: int) -> int:
    if value is None:
        return default
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValueError(
            f"{name} must be a whole number >= 1 (got {value!r}); omit it for {default}"
        ) from None
    if number < 1:
        raise ValueError(f"{name} must be >= 1 (got {number}); omit it for {default}")
    return number


def as_boolean(value: object) -> bool:
    if isinstance(value, str):
        return value.strip().lower() not in ("", "false", "0", "no", "off")
    return bool(value)


def resolve_path(root: Path, path: object) -> Path:
    return root / Path(str(path))


def require_argument[T](value: T | UnsetType, key: str, tool_name: str) -> T:
    if value is UNSET:
        raise ValueError(f"{tool_name}: missing required argument {key!r}")
    return value
```

**`tests/substrate_tools/test_utils.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests how a tool reads a whole number, a yes or no, a path and a required argument."""

from pathlib import Path

import pytest
from msgspec import UNSET

from substrate_tools.utils import as_boolean, positive_integer, require_argument, resolve_path


def test_a_number_that_is_not_given_is_the_default():
    assert positive_integer(None, "limit", 20) == 20


@pytest.mark.parametrize(("value", "number"), [(3, 3), ("5", 5), (2.9, 2), (True, 1)])
def test_a_number_is_read_from_what_the_model_sent(value, number):
    assert positive_integer(value, "limit", 20) == number


@pytest.mark.parametrize("value", [0, -1, "0"])
def test_a_number_below_one_is_refused_by_its_name(value):
    with pytest.raises(ValueError, match=r"^limit must be >= 1 \(got -?\d\); omit it for 20$"):
        positive_integer(value, "limit", 20)


@pytest.mark.parametrize("value", ["x", "", [1], {"limit": 1}])
def test_a_value_that_is_no_number_is_refused_by_its_name(value):
    with pytest.raises(ValueError, match=r"^limit must be a whole number >= 1 \(got "):
        positive_integer(value, "limit", 20)


@pytest.mark.parametrize("value", [True, 1, "true", "True", "yes", "1"])
def test_a_yes_is_true(value):
    assert as_boolean(value) is True


@pytest.mark.parametrize("value", [False, 0, None, "", "false", "False", "0", " NO ", "off"])
def test_a_no_is_false_in_any_spelling(value):
    assert as_boolean(value) is False


@pytest.mark.parametrize(
    ("given", "resolved"), [("a", "/work/a"), ("/b", "/b"), (None, "/work/None")]
)
def test_a_relative_path_is_under_the_root(given, resolved):
    assert resolve_path(Path("/work"), given) == Path(resolved)


def test_a_required_argument_that_was_left_out_is_refused():
    with pytest.raises(ValueError, match=r"^run: missing required argument 'name'$"):
        require_argument(UNSET, "name", "run")


def test_a_required_argument_may_be_null():
    assert require_argument(None, "name", "run") is None
```

### Content assertions

- `sh -c '! grep -nw "Any" src/substrate_tools/utils.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_tools/utils.py tests/substrate_tools/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,B006,N802,N806,E722,BLE001,S110,B904,PT011 src/substrate_tools/utils.py tests/substrate_tools/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_tools/utils.py tests/substrate_tools/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_tools` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 16: `positive_integer` takes what `int` takes; `require_argument` gives back the type it was given.
- 17: the values are named in words.
- 19: `from None` stays. `describe_error` adds the cause to the text a model reads, and that text does not change.

## done criteria

No signature in the module holds `Any`.

## notes

A model can send a list or an object where a number belongs. `int` raises `TypeError` for it, and the helper turns that into the refusal, so the type of `value` is narrower than what arrives and the test sends both.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
