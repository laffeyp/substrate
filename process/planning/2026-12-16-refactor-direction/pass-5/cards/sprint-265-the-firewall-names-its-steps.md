---
id: 265
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 265 — the firewall names its steps

## scope

`firewall_check` calls named steps, where it holds two functions of its own and two imports. `refuse_unscreened` raises the `FirewallViolationError` that two modules build for themselves; cards 274 and 278 move them to it.

## prerequisites

- 261 (names the error)
- 263 (writes `added_files`)

## context_files

- `../standards/python-form.md`, rules 12, 14 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/solver/firewall.py`, as card 261 leaves it
- `research/swebench/utils.py`
- `research/tests/swebench/solver/test_swebench_firewall_parser.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `firewall_check` takes an instance and gives the pair it gives today, with the same words, for every form of a test's id: with `::`, with a class or a module in brackets, and as a line of description of 12 characters or more.
- An id that cannot be found in the test patch is a leak.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solver/firewall.py`
- `research/tests/swebench/solver/test_swebench_firewall_parser.py`

### Edits

1. **`research/swebench/solver/firewall.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks that a SWE-bench instance can be solved without the solver seeing its held-out tests."""

from __future__ import annotations

import ast
import re
from collections.abc import Mapping
from typing import Any

from research.swebench.utils import added_files

_DOTTED_NAME = re.compile(r"\(([\w.]+)\)")
_SHORTEST_DESCRIPTION = 12


class FirewallViolationError(ValueError):
    def __init__(self, instance_id: str, reason: str) -> None:
        super().__init__(f"instance {instance_id} fails the firewall: {reason}")
        self.instance_id = instance_id
        self.reason = reason


def refuse_unscreened(instance: Mapping[str, Any]) -> None:
    is_screened, reason = firewall_check(instance)
    if not is_screened:
        raise FirewallViolationError(str(instance.get("instance_id", "?")), reason)


def firewall_check(instance: Mapping[str, Any]) -> tuple[bool, str]:
    test_patch = str(instance.get("test_patch", ""))
    shared = added_files(str(instance.get("patch", ""))) & added_files(test_patch)
    if shared:
        return (False, f"patch and test_patch share files (grade leak): {sorted(shared)}")
    leaked = [test for test in _failing_tests(instance) if not _is_added_by(test_patch, test)]
    if leaked:
        return (
            False,
            f"FAIL_TO_PASS tests not added by test_patch (pre-existing -> leak): {leaked[:3]}",
        )
    return (True, "firewall ok")


def _failing_tests(instance: Mapping[str, Any]) -> list[str]:
    tests = instance.get("FAIL_TO_PASS", [])
    return [str(test) for test in (ast.literal_eval(tests) if isinstance(tests, str) else tests)]


def _is_added_by(test_patch: str, test_id: str) -> bool:
    files = added_files(test_patch)
    if "::" in test_id:
        return test_id.split("::")[0] in files
    if any(f"/{file}".endswith(f"/{module}") for module in _modules_of(test_id) for file in files):
        return True
    return _is_described_in(test_patch, test_id.strip())


def _modules_of(test_id: str) -> list[str]:
    dotted = _DOTTED_NAME.search(test_id)
    if dotted is None:
        return []
    parts = dotted.group(1).split(".")
    modules = [parts]
    if len(parts) >= 2 and _is_class(parts[-1]):
        modules.append(parts[:-1])
    if len(parts) >= 3 and _is_class(parts[-2]) and not _is_class(parts[-1]):
        modules.append(parts[:-2])
    return ["/".join(module) + ".py" for module in modules]


def _is_class(name: str) -> bool:
    return name[:1].isupper()


def _is_described_in(test_patch: str, description: str) -> bool:
    if len(description) < _SHORTEST_DESCRIPTION:
        return False
    return any(
        line.startswith("+") and not line.startswith("+++") and description in line
        for line in test_patch.splitlines()
    )


__all__ = ["FirewallViolationError", "firewall_check", "refuse_unscreened"]
```

2. **`research/tests/swebench/solver/test_swebench_firewall_parser.py`**. Its imports. Old:

```python
from research.swebench.solver.firewall import firewall_check
```

New:

```python
import pytest

from research.swebench.solver.firewall import (
    FirewallViolationError,
    firewall_check,
    refuse_unscreened,
)
```

Two names. Old:

```python
def test_real_django_shape_passes_post_F7_round_2() -> None:
```

New:

```python
def test_real_django_shape_passes() -> None:
```

Old:

```python
def test_unittest_id_substring_leak_fails_closed_post_F7_round_2() -> None:
```

New:

```python
def test_unittest_id_substring_leak_fails_closed() -> None:
```

At the end of the file, new:

```python


def test_a_leaking_instance_is_refused_by_name() -> None:
    leaking = _instance(fail_to_pass=["tests/test_x.py::test_y"])

    with pytest.raises(FirewallViolationError, match="test__sprint-142") as refused:
        refuse_unscreened(leaking)

    assert refused.value.instance_id == "test__sprint-142"
    assert refused.value.reason == firewall_check(leaking)[1]


def test_a_screened_instance_is_not_refused() -> None:
    refuse_unscreened(
        _instance(
            test_patch=_test_patch_adding("tests/test_x.py"),
            fail_to_pass=["tests/test_x.py::test_y"],
        )
    )
```

### Content assertions

- `sh -c '! grep -nE "^ +(import|def) " research/swebench/solver/firewall.py | grep -v "__init__"'`
- `grep -q "def refuse_unscreened" research/swebench/solver/firewall.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/solver/firewall.py research/tests/swebench/solver/test_swebench_firewall_parser.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/solver/firewall.py research/tests/swebench/solver/test_swebench_firewall_parser.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/solver/firewall.py research/tests/swebench/solver/test_swebench_firewall_parser.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the files a patch adds come from `utils.py`.
- 14: each form of a test's id has its own step, and the first that answers returns.
- 17: two tests lose the names of a review and its round.

## done criteria

`firewall_check` reads as its two refusals.

## notes

`f"/{file}".endswith(f"/{module}")` says in one comparison what `file == module or file.endswith("/" + module)` said in two.

An instance stays the mapping the dataset gives. `firewall_check` is called by the scripts with that mapping, and the deck says why it has no type of its own.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its test, one concept.
