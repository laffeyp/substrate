---
id: 605
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 605 — a manifest is read key by key

*Committed in substrate-ui.*

## scope

`backend/applications/catalog.py` reads each key of a manifest in a function of its own. The kind of a slot and the way an application runs are held as the enums they are checked against, and what is done with a manifest that cannot be read is an enum, `OnError`. The check that could not fail goes.

## prerequisites

- 602 (the path, and the name of the package)
- 424 (takes `ManifestError` out)

## context_files

- `../standards/python-form.md`, rules 11, 14 and 16
- `../sdd-kit-3/AGENTS.md`
- `backend/applications/catalog.py`, `backend/applications/exceptions.py`
- `tests/orchestration/applications/test_application_manifests.py`, `test_shipped_manifests.py`
- `topologies/session/session_tools/listings.py`, the tool that reads the specs
- `server.py`, the line that loads the catalog

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every text of `ManifestError` stays, and of two faults in one manifest the same one is told.
- The order of the applications is the order of their files. Of two files with one name, the last gives the spec and the first its place.
- `spec_to_wire` gives the same JSON: both enums are `StrEnum`.
- A manifest that cannot be read is still passed over unless the caller asks for the error.

## artifact contract

### Files created

- none

### Files modified

- `backend/applications/catalog.py`
- `server.py`, one line
- `tests/orchestration/applications/test_application_manifests.py`, `test_shipped_manifests.py`: the argument and its import
- `scripts/dead_code_baseline.json`, one entry
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`backend/applications/catalog.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""An application and its manifest: its fields and slots, the scan of `manifests/`, its wire form.

A manifest that cannot be read is passed over, unless the caller asks for the error."""

from __future__ import annotations

import tomllib
from collections.abc import Iterator
from enum import StrEnum
from importlib.resources import as_file, files
from pathlib import Path
from typing import Any

from msgspec import Struct

from backend.applications.exceptions import ManifestError

_REQUIRED_TOP_LEVEL_KEYS = frozenset({"name", "description", "runs"})


class SlotKind(StrEnum):
    PROSE = "prose"
    LINE = "line"
    BOOL = "bool"
    INT = "int"
    CHOICE = "choice"


class ApplicationRuns(StrEnum):
    ONE_SHOT = "one-shot"
    SESSION = "session"
    SESSION_COMPOSITE = "session_composite"


class OnError(StrEnum):
    SKIP = "skip"
    RAISE = "raise"


class SlotSpec(Struct, frozen=True):
    kind: SlotKind
    required: bool = False
    default: Any = None
    choices: tuple[str, ...] = ()


class ApplicationSpec(Struct, frozen=True):
    name: str
    description: str
    runs: ApplicationRuns
    inputs_schema: dict[str, Any]
    output_kind: str
    default_bundle: str | None
    slots: dict[str, SlotSpec]


def _read_manifest(path: Path) -> dict[str, Any]:
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as error:
        raise ManifestError(path, f"TOML parse failed: {error}") from error
    except OSError as error:
        raise ManifestError(path, f"could not read: {error}") from error
    missing = _REQUIRED_TOP_LEVEL_KEYS - set(raw)
    if missing:
        raise ManifestError(path, f"missing top-level keys: {sorted(missing)}")
    return raw


def _name(raw: dict[str, Any], path: Path) -> str:
    name = raw["name"]
    if not isinstance(name, str) or not name:
        raise ManifestError(path, "`name` must be a non-empty string")
    return name


def _runs(raw: dict[str, Any], path: Path) -> ApplicationRuns:
    try:
        return ApplicationRuns(raw["runs"])
    except ValueError as error:
        allowed = [runs.value for runs in ApplicationRuns]
        raise ManifestError(
            path, f"`runs` must be one of {allowed}; got {raw['runs']!r}"
        ) from error


def _table(raw: dict[str, Any], key: str, path: Path) -> dict[str, Any]:
    table = raw.get(key, {})
    if not isinstance(table, dict):
        raise ManifestError(path, f"`[{key}]` must be a table")
    return table


def _default_bundle(raw: dict[str, Any], path: Path) -> str | None:
    bundle = raw.get("default_bundle")
    if bundle is not None and not isinstance(bundle, str):
        raise ManifestError(path, "`default_bundle` must be a string or absent")
    return bundle


def _slot_kind(raw: dict[str, Any], slot_name: str, path: Path) -> SlotKind:
    kind = str(raw.get("kind", "prose"))
    try:
        return SlotKind(kind)
    except ValueError as error:
        allowed = [slot_kind.value for slot_kind in SlotKind]
        raise ManifestError(
            path, f"[slots].{slot_name}.kind must be one of {allowed}; got {kind!r}"
        ) from error


def _slot(raw: object, slot_name: str, path: Path) -> SlotSpec:
    if not isinstance(raw, dict):
        raise ManifestError(path, f"[slots].{slot_name} must be a table")
    kind = _slot_kind(raw, slot_name, path)
    choices = raw.get("choices") or ()
    if kind is SlotKind.CHOICE and not choices:
        raise ManifestError(path, f"[slots].{slot_name}: kind='choice' requires `choices`")
    return SlotSpec(
        kind=kind,
        required=bool(raw.get("required", False)),
        default=raw.get("default"),
        choices=tuple(map(str, choices)) if isinstance(choices, (list, tuple)) else (),
    )


def _parse_manifest(path: Path) -> ApplicationSpec:
    raw = _read_manifest(path)
    return ApplicationSpec(
        name=_name(raw, path),
        description=str(raw["description"]),
        runs=_runs(raw, path),
        inputs_schema=_table(raw, "inputs", path),
        output_kind=str(_table(raw, "output", path).get("kind", "text")),
        default_bundle=_default_bundle(raw, path),
        slots={
            slot_name: _slot(slot, slot_name, path)
            for slot_name, slot in _table(raw, "slots", path).items()
        },
    )


def _scan(root: Path, on_error: OnError) -> Iterator[ApplicationSpec]:
    if not root.is_dir():
        return
    for manifest_path in sorted(root.glob("*.manifest.toml")):
        try:
            spec = _parse_manifest(manifest_path)
        except ManifestError:
            if on_error is OnError.RAISE:
                raise
            continue
        yield spec


def load_manifests(
    root: Path | None = None, *, on_error: OnError = OnError.SKIP
) -> dict[str, ApplicationSpec]:
    if root is not None:
        return {spec.name: spec for spec in _scan(root, on_error)}
    with as_file(files("backend.applications").joinpath("manifests")) as shipped:
        return {spec.name: spec for spec in _scan(shipped, on_error)}


class ApplicationCatalog:
    def __init__(self) -> None:
        self._specs: dict[str, ApplicationSpec] = {}

    def load(
        self, root: Path | None = None, *, on_error: OnError = OnError.SKIP
    ) -> dict[str, ApplicationSpec]:
        self._specs = load_manifests(root, on_error=on_error)
        return self._specs

    def specs(self) -> dict[str, ApplicationSpec]:
        return self._specs


def spec_to_wire(spec: ApplicationSpec) -> dict[str, Any]:
    return {
        "name": spec.name,
        "description": spec.description,
        "runs": spec.runs,
        "inputs_schema": spec.inputs_schema,
        "output_kind": spec.output_kind,
    }


__all__ = [
    "ApplicationCatalog",
    "ApplicationRuns",
    "ApplicationSpec",
    "OnError",
    "SlotKind",
    "SlotSpec",
    "load_manifests",
    "spec_to_wire",
]
```

2. **`server.py`**. Old:

```python
    app.applications.load(on_error="skip")
```

New:

```python
    app.applications.load()
```

3. The two tests:

```
perl -pi -e 's/on_error="raise"/on_error=OnError.RAISE/g; s/^from backend\.applications\.catalog import ApplicationSpec, load_manifests/from backend.applications.catalog import ApplicationSpec, OnError, load_manifests/' tests/orchestration/applications/test_application_manifests.py tests/orchestration/applications/test_shipped_manifests.py
uv run --project . ruff format backend/applications/catalog.py tests/orchestration/applications
```

4. **`WORKING_AGREEMENT.md`**, the row of the application manifests, as card 424 leaves it. Old:

```
`ApplicationRuns`, `load_manifests`,
```

New:

```
`ApplicationRuns`, `OnError` (whether a manifest that cannot be read is passed over or raised), `load_manifests`,
```

5. **`scripts/dead_code_baseline.json`**. Old:

```json
    {
      "file": "backend/applications/catalog.py",
      "kind": "unused variable",
      "symbol": "required",
```

New:

```json
    {
      "file": "backend/applications/catalog.py",
      "kind": "unused variable",
      "symbol": "default_bundle",
      "note": "the manifests write it and the tests read it"
    },
    {
      "file": "backend/applications/catalog.py",
      "kind": "unused variable",
      "symbol": "required",
```

### Content assertions

- `sh -c '! git grep -nE "on_error=\"" -- "*.py" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- The wire form is the one of today, word for word:

```
uv run --project . python -c '
import msgspec
from backend.applications.catalog import OnError, load_manifests, spec_to_wire
wire = msgspec.json.decode(msgspec.json.encode([spec_to_wire(spec) for spec in load_manifests(on_error=OnError.RAISE).values()]))
assert [(entry["name"], entry["runs"], entry["output_kind"]) for entry in wire] == [
    ("best_of_n_verified", "one-shot", "verified-answer"),
    ("code_review", "one-shot", "review-transcript"),
    ("daily", "session", "session"),
    ("pair_coding", "session_composite", "session"),
    ("research_sweep", "one-shot", "synthesis"),
]
'
```

### Command exit codes

- `uv run --project . ruff check backend/applications server.py tests/orchestration/applications` returns 0
- `uv run --project . ruff format --check backend/applications server.py tests/orchestration/applications` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,B904 backend/applications/catalog.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/applications/catalog.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/applications tests/orchestration/tools/test_list_tools.py tests/orchestration/command_line/test_chat_slash_commands.py tests/test_server_applications_223.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_server_applications_223.py` reads `/api/applications` from a served backend, and `test_list_tools.py` reads the same specs through the tools.

## rules

- 11: the check for one name in two packages of manifests goes. There is one package, so nothing could reach it.
- 14: each function reads one key and refuses it.
- 16: a fixed set of choices is an `Enum`, held as the enum once it is checked.

## done criteria

A manifest is checked where it is read, and the code after that trusts its types.

## notes

The arguments of `ApplicationSpec` are worked out in the order the checks had, so the first fault told is the same.

`BOOL`, `INT`, `LINE`, `PROSE`, `ONE_SHOT`, `SESSION_COMPOSITE` and `required` stay in `scripts/dead_code_baseline.json`: the manifests write them, and no Python names them. Card 607 takes `SESSION_COMPOSITE` out. `default_bundle` comes in: until now a local variable of the same name hid from vulture that only the tests read the field.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and the argument its callers give, one concept.
