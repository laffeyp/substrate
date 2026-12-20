---
id: 904
status: pending
phase: 5
pass_kind: functional
---

# Sprint 904 — a played scene has a type

*Committed in substrate-ui.*

## scope

`scene_report.py` names the three fields of a played scene in `Played`, and neither it nor `stable_names.py` takes or gives a bare `Any`. What both compute stays.

## prerequisites

- 900

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/observation/scene_report.py`, `harness/observation/stable_names.py`
- `tests/test_observation_tool.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A recording stays a dict, with the keys `steps`, `seconds` and `failed`, so the files `--out` writes keep their form.
- Both modules give the same values for the same arguments.

## artifact contract

### Files created

- none

### Files modified

- `harness/observation/scene_report.py`
- `harness/observation/stable_names.py`

### Edits

1. **`harness/observation/scene_report.py`**. Old:

```python
from typing import Any

SHOWN_CHARACTERS = 240


def first_difference(first: Any, second: Any, path: str = "") -> tuple[str, Any, Any] | None:
```

New:

```python
from typing import Any, TypedDict

SHOWN_CHARACTERS = 240


class Played(TypedDict):
    steps: list[list[Any]]
    seconds: float
    failed: str


def first_difference(
    first: object, second: object, path: str = ""
) -> tuple[str, object, object] | None:
```

Old:

```python
def shown(value: Any) -> str:
```

New:

```python
def shown(value: object) -> str:
```

Old:

```python
def differences(first: dict[str, Any], second: dict[str, Any]) -> list[str]:
```

New:

```python
def differences(first: dict[str, Played], second: dict[str, Played]) -> list[str]:
```

2. **`harness/observation/stable_names.py`**. The line `from typing import Any` goes. Old:

```python
    def stable(self, value: Any, key: str = "") -> Any:
```

New:

```python
    def stable(self, value: object, key: str = "") -> object:
```

Old:

```python
    def _stable_number(value: float, key: str) -> Any:
```

New:

```python
    def _stable_number(value: float, key: str) -> float | str:
```

### Content assertions

- `sh -c '! grep -nw "Any" harness/observation/stable_names.py'`
- Both modules answer as they did. The command loads the old ones beside the new and gives both the same values:

```
bash -c '
set -eu
old=$(mktemp -d)
for name in scene_report stable_names; do git show "HEAD:harness/observation/$name.py" > "$old/old_$name.py"; done
PYTHONPATH="$old:harness/observation" uv run --project . python - <<PY
from pathlib import Path
import old_scene_report, old_stable_names, scene_report, stable_names
value = {"session_id": "s_" + "a" * 24, "pid": 7, "port": 80, "ratio": 0.5, "n": 3, "ok": True, "none": None, "took_ms": 4, "tokens": 9,
         "at": "2026-12-13T01:02:03Z", "call_site": "x:12", "rows": [("/tmp/x/y", {"t": 1}), b"raw"]}
folders = [Path("/tmp/x")]
assert old_stable_names.StableNames(folders).stable(value) == stable_names.StableNames(folders).stable(value)
one = {"a": {"steps": [["read", {"b": [1, 2]}], ["trace", [1, 2, 3]]], "seconds": 1.0, "failed": ""}, "c": {"steps": [], "seconds": 0.1, "failed": "x"}}
two = {"a": {"steps": [["read", {"b": [1, 3]}], ["trace", [1, 3]]], "seconds": 1.0, "failed": "y"}}
assert old_scene_report.differences(one, two) == scene_report.differences(one, two)
assert len(scene_report.differences(one, two)) == 4
PY
'
```

### Command exit codes

- `uv run --project . ruff check harness/observation` returns 0
- `uv run --project . ruff format --check harness/observation` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 harness/observation/scene_report.py harness/observation/stable_names.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/observation/scene_report.py harness/observation/stable_names.py` returns 0
- `uv run --project . python -m pytest tests/test_observation_tool.py tests/test_store_compatibility.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 16: the fields of a played scene stand in one place. `TypedDict` keeps it a dict, which the recordings on disk and the tests make. A value of any kind is `object`, which the functions narrow before they use it.

## done criteria

Neither file breaks a code of the standard, with no ignore.

## notes

In the second assertion the report has four lines: the scene that did not play in B, the step `read`, the row of `trace` that only A has, and the scene played once.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
