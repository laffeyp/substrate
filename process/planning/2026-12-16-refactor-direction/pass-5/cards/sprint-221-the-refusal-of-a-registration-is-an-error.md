---
id: 221
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 221 — the refusal of a pre-registration is an error with a home

## scope

`PreregistrationViolation` becomes `PreregistrationViolationError` in `research/assay/exceptions.py`, with its reasons as an enum. `preregistration.py` reads each field of the file in a function of its own.

## prerequisites

- 164, 166, 178 (the last cards that run a command over `research/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/assay/preregistration.py`
- `research/assay/suite.py`
- `research/tests/assay/test_assay_preregistration.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The error is still a `ValueError`, with `path`, `reason` and `detail`, and its text is the same, letter for letter. Each reason is equal to the string it was.
- The fields of a file are checked in the same order: the file, its JSON, `arms_hash`, `comparator`, `graded_rate_floor`.
- Every fingerprint is the same for the same arms and parameters, so every pre-registration and cells file on disk still matches.

## artifact contract

### Files created

- `research/assay/exceptions.py`

### Files modified

- `research/assay/preregistration.py`
- `research/tests/assay/test_assay_preregistration.py`, the name and one import

### Edits

1. **`research/assay/exceptions.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The error a pre-registration is refused with, and the reasons it gives."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path


class ViolationReason(StrEnum):
    MISSING_FILE = "missing_file"
    NOT_JSON = "not_json"
    ARMS_MISMATCH = "arms_mismatch"
    MISSING_COMPARATOR = "missing_comparator"
    MALFORMED_COMPARATOR = "malformed_comparator"
    MALFORMED_GRADED_RATE_FLOOR = "malformed_graded_rate_floor"


class PreregistrationViolationError(ValueError):
    def __init__(self, path: Path | str, reason: ViolationReason, detail: str) -> None:
        super().__init__(f"pre-registration {path}: {reason} — {detail}")
        self.path = str(path)
        self.reason = reason
        self.detail = detail
```

2. **`research/assay/preregistration.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks a pre-registration file's fields and refuses a run whose arms differ from it."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TypeGuard

from research.assay.exceptions import PreregistrationViolationError, ViolationReason
from research.assay.suite import Arm

REQUIRED_COMPARATOR_FIELDS = ("source", "split", "model", "resolve_rate")

ARM_PARAM_KEYS = ("models", "n", "max_rounds")

type ArmParameters = Mapping[str, Mapping[str, object]]


@dataclass(frozen=True)
class Preregistration:
    path: str
    arms_hash: str
    comparator: dict[str, Any]
    raw: dict[str, Any]
    graded_rate_floor: float = 1.0


def fingerprint(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()[:12]


def arms_fingerprint(arms: Iterable[Arm], *, params_by_arm: ArmParameters | None = None) -> str:
    built = sorted(arms, key=lambda arm: arm.name)
    parameters = params_by_arm or {}
    _refuse_parameters_of_no_arm(built, parameters)
    return fingerprint([_arm_row(arm, parameters.get(arm.name, {})) for arm in built])


def _refuse_parameters_of_no_arm(arms: Sequence[Arm], parameters: ArmParameters) -> None:
    names = {arm.name for arm in arms}
    stale = sorted(set(parameters) - names)
    if stale:
        raise ValueError(
            f"params_by_arm has keys with no matching arm: {stale}. Built arms: "
            f"{sorted(names)!r}. This is almost always a rename mistake — every "
            "params_by_arm key must be the name of an arm being built."
        )


def _arm_row(arm: Arm, parameters: Mapping[str, object]) -> dict[str, object]:
    row: dict[str, object] = {"name": arm.name, "role": arm.role}
    for key in ARM_PARAM_KEYS:
        if key in parameters:
            value = parameters[key]
            row[key] = sorted(value) if isinstance(value, list) else value
    return row


def load_preregistration(path: Path | str) -> Preregistration:
    place = Path(path)
    raw = _read_object(place)
    return Preregistration(
        path=str(place),
        arms_hash=_arms_hash(place, raw),
        comparator=_comparator(place, raw),
        raw=raw,
        graded_rate_floor=_graded_rate_floor(place, raw),
    )


def _read_object(place: Path) -> dict[str, Any]:
    if not place.exists():
        raise PreregistrationViolationError(
            place,
            ViolationReason.MISSING_FILE,
            f"expected a committed pre-reg at {place}; "
            "see docs/benchmarking/benchmarking-preregistration-template.md",
        )
    try:
        raw = json.loads(place.read_text())
    except json.JSONDecodeError as error:
        raise PreregistrationViolationError(
            place, ViolationReason.NOT_JSON, str(error)
        ) from error
    if not isinstance(raw, dict):
        raise PreregistrationViolationError(
            place,
            ViolationReason.NOT_JSON,
            f"expected a JSON object at the top level, got {type(raw).__name__}",
        )
    return raw


def _arms_hash(place: Path, raw: Mapping[str, object]) -> str:
    arms_hash = raw.get("arms_hash")
    if not isinstance(arms_hash, str) or not arms_hash:
        raise PreregistrationViolationError(
            place,
            ViolationReason.ARMS_MISMATCH,
            "arms_hash field is missing or not a non-empty string",
        )
    return arms_hash


def _comparator(place: Path, raw: Mapping[str, object]) -> dict[str, Any]:
    comparator = raw.get("comparator")
    if not isinstance(comparator, dict):
        raise PreregistrationViolationError(
            place,
            ViolationReason.MISSING_COMPARATOR,
            "comparator: {source, split, model, resolve_rate} is required — a confirmatory number "
            "without a public anchor is unreadable (Kapoor & Narayanan 2024)",
        )
    missing = [field for field in REQUIRED_COMPARATOR_FIELDS if field not in comparator]
    if missing:
        raise PreregistrationViolationError(
            place,
            ViolationReason.MALFORMED_COMPARATOR,
            f"missing fields {missing}; need {list(REQUIRED_COMPARATOR_FIELDS)}",
        )
    rate = comparator["resolve_rate"]
    if not _is_rate(rate):
        raise PreregistrationViolationError(
            place,
            ViolationReason.MALFORMED_COMPARATOR,
            f"resolve_rate must be a number in [0, 1]; got {rate!r}",
        )
    return comparator


def _graded_rate_floor(place: Path, raw: Mapping[str, object]) -> float:
    floor = raw.get("graded_rate_floor", 1.0)
    if not _is_rate(floor):
        raise PreregistrationViolationError(
            place,
            ViolationReason.MALFORMED_GRADED_RATE_FLOOR,
            f"graded_rate_floor must be a number in [0, 1]; got {floor!r}",
        )
    return float(floor)


def _is_rate(value: object) -> TypeGuard[float]:
    return isinstance(value, int | float) and 0.0 <= value <= 1.0


def check_arms_match(
    pre: Preregistration, arms: Sequence[Arm], *, params_by_arm: ArmParameters | None = None
) -> None:
    observed = arms_fingerprint(arms, params_by_arm=params_by_arm)
    if observed != pre.arms_hash:
        raise PreregistrationViolationError(
            pre.path,
            ViolationReason.ARMS_MISMATCH,
            f"observed arms_hash={observed} (arms={sorted(arm.name for arm in arms)!r}) "
            f"does not match pre-reg arms_hash={pre.arms_hash}; either the arms drifted or the "
            "pre-reg names a different matrix — either way, this is not a confirmatory run",
        )


def guard(
    preg_path: Path | str, arms: Sequence[Arm], *, params_by_arm: ArmParameters | None = None
) -> Preregistration:
    pre = load_preregistration(preg_path)
    check_arms_match(pre, arms, params_by_arm=params_by_arm)
    return pre


__all__ = [
    "ARM_PARAM_KEYS",
    "Preregistration",
    "REQUIRED_COMPARATOR_FIELDS",
    "arms_fingerprint",
    "check_arms_match",
    "fingerprint",
    "guard",
    "load_preregistration",
]
```

3. **`test_assay_preregistration.py`**. Old:

```python
from research.assay.preregistration import (
    ARM_PARAM_KEYS,
    REQUIRED_COMPARATOR_FIELDS,
    Preregistration,
    PreregistrationViolation,
    arms_fingerprint,
```

New:

```python
from research.assay.exceptions import PreregistrationViolationError, ViolationReason
from research.assay.preregistration import (
    ARM_PARAM_KEYS,
    REQUIRED_COMPARATOR_FIELDS,
    Preregistration,
    arms_fingerprint,
```

Old:

```python
    exc = PreregistrationViolation("path", "arms_mismatch", "detail")
    assert isinstance(exc, ValueError)
```

New:

```python
    error = PreregistrationViolationError("path", ViolationReason.ARMS_MISMATCH, "detail")

    assert isinstance(error, ValueError)
    assert str(error) == "pre-registration path: arms_mismatch — detail"
```

Then the other uses of the name, and the format:

```
perl -pi -e 's/\bPreregistrationViolation\b/PreregistrationViolationError/g' research/tests/assay/test_assay_preregistration.py
uv run --locked --extra dev --python 3.12 ruff format research/assay/exceptions.py research/assay/preregistration.py research/tests/assay/test_assay_preregistration.py
```

### Content assertions

- `sh -c '! git grep -nw "PreregistrationViolation" -- "*.py" ":(exclude)process"'`
- The fingerprint of the arms with their parameters is the one the old code gave:

```
uv run --locked --extra dev --python 3.12 python -c '
from research.assay.preregistration import arms_fingerprint, fingerprint
from research.assay.suite import Arm
arms = [Arm("b", None, role="baseline"), Arm("a", None)]
rows = [{"name": "a", "role": "full", "models": ["x", "y"], "n": 3}, {"name": "b", "role": "baseline"}]
given = {"a": {"models": ["y", "x"], "n": 3, "max_steps": 8}}
assert arms_fingerprint(arms, params_by_arm=given) == fingerprint(rows)
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/assay research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/assay/exceptions.py research/assay/preregistration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_preregistration.py tests/test_structure.py` returns 0

## observation contract

The tests write real files and read them through `load_preregistration` and `guard`.

## rules

- 6: the error stands in an errors module and its name ends in `Error`.
- 14: each field is read and checked by one function, where `load_preregistration` did all of it.
- 16: the six reasons are an enum; a rate is checked in one place, where it was checked in two.

## done criteria

`PreregistrationViolationError` is the one name of the refusal.

## notes

The name gains `Error` as the nine names of pass 3 did, and the place is rule 6's. `research/` is not installed, so nothing outside this repository imports the old name, and none is kept.

`arms_fingerprint` took an `Iterable` and went through it twice, so a generator gave the fingerprint of no arms. It now reads the arms once.

`Preregistration` keeps its `@dataclass` until the annotations come out, after pass 6.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, its errors and the name in its test, one concept.
