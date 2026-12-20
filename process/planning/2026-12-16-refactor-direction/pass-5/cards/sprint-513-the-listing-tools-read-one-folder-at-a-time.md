---
id: 513
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 513 — the listing tools read one folder at a time

*Committed in substrate-ui.*

## scope

In `session_tools/listings.py` the row of one session's folder, the question whether a row is wanted and the listing itself are three functions, and the module imports at its top. `_make_list_records_impl` leaves the complexity baseline.

## prerequisites

- 408 (changes the imports of the module)
- 512 (changes `scripts/complexity_baseline.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_tools/listings.py`
- `tests/orchestration/tools/test_list_tools.py`, `test_count_arguments.py`, `test_substrate_tool_arguments.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each tool gives the answer it gives today, key for key, newest record first, and refuses a wrong `limit` or `since_ts` before it reads a folder.
- A folder whose manifest cannot be read is left out, and one with no manifest is listed. A manifest that reads as `null`, a list or a number fails the call.
- The status of a row is asked before its time, its topology and its name.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_tools/listings.py`
- `tests/orchestration/tools/test_list_tools.py`, three tests more
- `scripts/complexity_baseline.json`, one entry goes

### Edits

1. **`topologies/session/session_tools/listings.py`**, lines 5–14, as card 408 leaves them. Old:

```python
from __future__ import annotations

from collections.abc import Sequence
from functools import partial
from pathlib import Path
from typing import Any, Final, Protocol

from msgspec import UNSET, Struct
from substrate import run_name
from substrate_tools.tool import Tool, ToolContext
from substrate_tools.utils import positive_integer
```

New:

```python
from __future__ import annotations

import json
import time
from collections.abc import Sequence
from functools import partial
from pathlib import Path
from typing import Any, Final, Protocol

from msgspec import UNSET, Struct
from substrate import run_name
from substrate_tools.tool import Tool, ToolContext
from substrate_tools.utils import positive_integer
from topologies.session.session_management.session_catalog.manifest import SessionStatus
```

Lines 63–126, `_make_list_records_impl`. New:

```python
def _manifest_of(folder: Path) -> dict[str, Any]:
    path = folder / "manifest.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))  # type: ignore[no-any-return]


def _modified_at(folder: Path) -> float:
    try:
        return folder.stat().st_mtime
    except OSError:
        return 0.0


def _topology_of(record_root: Path, manifest: dict[str, Any]) -> str | None:
    recorded = run_name(str(record_root)) if record_root.exists() else None
    if recorded is not None:
        return recorded
    named = manifest.get("topology")
    return named if isinstance(named, str) else None


def _record_row(folder: Path) -> dict[str, Any] | None:
    try:
        manifest = _manifest_of(folder)
    except (OSError, ValueError):
        return None
    record_root = folder / "record" if (folder / "record").exists() else folder
    created_at = manifest.get("created_at")
    return {
        "session_id": folder.name,
        "record_root": str(record_root) if record_root.exists() else None,
        "created_at": _modified_at(folder) if created_at is None else created_at,
        "status": manifest.get("status"),
        "name": manifest.get("name"),
        "topology": _topology_of(record_root, manifest),
    }


def _created_at(row: dict[str, Any]) -> float:
    return float(row["created_at"] or 0.0)


def _is_wanted(row: dict[str, Any], args: ListRecordsArgs, since: float | None) -> bool:
    if args.status is not None and row["status"] != args.status:
        return False
    if since is not None and _created_at(row) < since:
        return False
    wanted = {"topology": args.topology, "name": args.session_name}
    return all(value is None or row[key] == value for key, value in wanted.items())


def _make_list_records_impl(
    records_root: Path, args: ListRecordsArgs, ctx: ToolContext | None = None
) -> dict[str, Any]:
    since = float(args.since_ts) if args.since_ts is not UNSET else None
    limit = positive_integer(args.limit, "limit", 20)
    if not records_root.is_dir():
        return {"records": [], "count": 0}
    rows = [_record_row(folder) for folder in records_root.iterdir() if folder.is_dir()]
    wanted = [row for row in rows if row is not None and _is_wanted(row, args, since)]
    newest = sorted(wanted, key=_created_at, reverse=True)[:limit]
    return {"records": newest, "count": len(newest), "generated_at": time.time()}
```

In `_make_list_sessions_impl`, the import and the blank line below it go:

```python
    from topologies.session.session_management.session_catalog.manifest import SessionStatus

```

2. **`tests/orchestration/tools/test_list_tools.py`**, an import. Old:

```python
from pathlib import Path

from topologies.session.session_tools.listings import make_list_applications
```

New:

```python
from pathlib import Path

import pytest

from topologies.session.session_tools.listings import make_list_applications
```

At its end, three new tests:

```python


def _write_manifest(root: Path, session_id: str, text: str) -> None:
    (root / session_id).mkdir()
    (root / session_id / "manifest.json").write_text(text, encoding="utf-8")


def test_a_record_of_another_status_is_passed_over_before_its_time_is_read(tmp_path: Path) -> None:
    _write_manifest(tmp_path, "s_ended", '{"created_at": "soon", "status": "ended"}')

    listed = run_decoded(make_list_records(tmp_path), [{"status": "parked", "since_ts": 1}])

    assert listed["count"] == 0


def test_a_manifest_that_cannot_be_read_is_left_out(tmp_path: Path) -> None:
    _write_manifest(tmp_path, "s_torn", '{"status": ')
    _write_manifest(tmp_path, "s_whole", '{"status": "parked"}')

    listed = run_decoded(make_list_records(tmp_path), [{}])

    assert [row["session_id"] for row in listed["records"]] == ["s_whole"]


def test_a_manifest_that_holds_null_fails_the_call(tmp_path: Path) -> None:
    _write_manifest(tmp_path, "s_null", "null")

    with pytest.raises(AttributeError, match="'NoneType' object has no attribute 'get'"):
        run_decoded(make_list_records(tmp_path), [{}])
```

3. The baseline:

```
uv run --project . python scripts/check_complexity.py --prune
```

### Content assertions

- The new tests pass on the module as the last card left it. This runs after edit 2 and before edit 1: `uv run --project . python -m pytest tests/orchestration/tools/test_list_tools.py -q -p no:cacheprovider` returns 0
- `sh -c '! grep -nE "^ +(from|import) " topologies/session/session_tools/listings.py'`
- `sh -c '! grep -n "listings.py" scripts/complexity_baseline.json'`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_tools tests/orchestration/tools` returns 0
- `uv run --project . ruff format --check topologies/session/session_tools tests/orchestration/tools` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904 topologies/session/session_tools/listings.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_tools/listings.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/tools tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_substrate_tool_arguments.py` holds each tool to a recorded table of answers, and the three new tests hold what is asked first and what becomes of a damaged manifest.

## rules

- 14: the old function read, filtered and sorted in 64 lines, with a nested function that read its variables.
- 19: the errors of a manifest that cannot be read are caught where its folder is passed over. One that is not there, and one that holds `null`, are told apart from it.

## done criteria

No function of the module is over the limit of complexity.

## notes

One manifest that holds `null` fails the whole list with `AttributeError`, as today. The deck reports it.

`run_name` is asked for every folder, as today. The three arguments that name a value are compared as they came, because a model may send anything.

`run_topology.py` and `assembly.py` were read against the rules and do not change here. The boolean that `ApplicationStarter.start` takes by its place is the signature of `OneShotRuns.start`, which `backend` has.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file and its test, one concept.
