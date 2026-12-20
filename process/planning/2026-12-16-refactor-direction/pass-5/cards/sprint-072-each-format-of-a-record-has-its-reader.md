---
id: 072
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 072 — each format of a record has its reader

## scope

In `src/substrate_tools/record_tools.py` a class, `_RecordInspector`, holds the key that signs a cursor and the cap on tokens, reads what a call asks for once, and hands it to the reader of its format. The readers are a table of functions, in place of one function of 150 lines and a chain of tests.

## prerequisites

- 062 (types the helpers it calls)
- 064 (types the context)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_tools/record_tools.py`
- `src/substrate_tools/utils.py`, as card 062 leaves it
- `src/substrate/record/projections/summary.py`, `run_name`
- `tests/substrate_tools/test_inspect_record.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `make_inspect_record`, `INSPECT_RECORD_SCHEMA`, `InspectRecordArgs`, `cap_tokens`, `sign_cursor`, `verify_cursor` and the two constants keep their names and what they take and give.
- The checks come in the same order: the filter, the cursor, the record's name, the limit, the record itself, the format.
- Every answer keeps its keys and their order, every refusal its text, and a cursor the fields it holds, in their order.
- The fields of `InspectRecordArgs` stay `Any`: a test of substrate-ui reads them.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_tools/record_tools.py`
- `tests/substrate_tools/test_inspect_record.py`

### Edits

Line numbers are those of the files at `de6c351f`; cards 014 and 061 change only the names of packages.

Lines 7–25. Old:

```python
import base64
import hashlib
import hmac
import os
from functools import partial
from pathlib import Path
from typing import Any

import msgspec
from msgspec import UNSET, Struct

from substrate_language_models.token_count import count_tokens
from substrate_tools.tool import TOOL_NAME_INSPECT_RECORD, Tool, ToolContext
from substrate_tools.utils import positive_integer, require_argument
from substrate.record.record_reader import read_first_envelope, read_record
from substrate.record.projections.divergence import first_divergence
from substrate.record.projections.graph import run_graph
from substrate.record.projections.narration import narrate, narration_summary
from substrate.record.projections.summary import run_name
```

New:

```python
import base64
import hashlib
import hmac
import os
from collections.abc import Callable
from enum import StrEnum
from itertools import islice
from pathlib import Path
from typing import Any, SupportsInt

import msgspec
from msgspec import UNSET, Struct

from substrate.record.projections.divergence import first_divergence
from substrate.record.projections.graph import ProducerInstance, run_graph
from substrate.record.projections.narration import narrate, narration_summary
from substrate.record.projections.summary import run_name
from substrate.record.record_reader import read_first_envelope, read_record
from substrate_language_models.token_count import count_tokens
from substrate_tools.tool import TOOL_NAME_INSPECT_RECORD, Tool, ToolContext
from substrate_tools.utils import positive_integer, require_argument


class RecordFormat(StrEnum):
    SUMMARY = "summary"
    NARRATE = "narrate"
    EVENTS = "events"
    FIRST_DIVERGENCE = "first_divergence"
    RUN_GRAPH = "run_graph"
```

Lines 41–44, inside `INSPECT_RECORD_SCHEMA`. Old:

```python
        "format": {
            "type": "string",
            "enum": ["summary", "narrate", "events", "first_divergence", "run_graph"],
        },
```

New:

```python
        "format": {"type": "string", "enum": [known.value for known in RecordFormat]},
```

Lines 73–74. Old:

```python
DEFAULT_CAP_TOKENS = 1024
CAP_HEADROOM_FRACTION = 0.25
```

New:

```python
DEFAULT_CAP_TOKENS = 1024
CAP_HEADROOM_FRACTION = 0.25
_CHARS_OF_A_TOKEN = 4
_NO_LIMIT = 10**9
_NEAR_RECORDS_SHOWN = 5
_NEAR_ENTRIES_READ = 50
```

Lines 104–348, from `def _filter_events` to the end. New:

```python
class _Request:
    def __init__(
        self,
        record: str,
        format: str,
        wanted: dict[str, Any],
        limit: str | SupportsInt | None,
        next_seq: int = 0,
        compare_record: object = None,
    ) -> None:
        self._record = record
        self._format = format
        self._wanted = wanted
        self._limit = limit
        self._next_seq = next_seq
        self._compare_record = compare_record

    @property
    def record(self) -> str:
        return self._record

    @property
    def format(self) -> str:
        return self._format

    @property
    def wanted(self) -> dict[str, Any]:
        return self._wanted

    @property
    def limit(self) -> str | SupportsInt | None:
        return self._limit

    @property
    def next_seq(self) -> int:
        return self._next_seq

    @property
    def compare_record(self) -> object:
        return self._compare_record

    @property
    def root(self) -> Path:
        return Path(self.record)


class _RecordInspector:
    def __init__(self, hmac_key: bytes, token_cap: int) -> None:
        self._hmac_key = hmac_key
        self._token_cap = token_cap
        self._readers: dict[str, Callable[[_Request], dict[str, Any]]] = {
            RecordFormat.SUMMARY: _summary,
            RecordFormat.NARRATE: self._narration,
            RecordFormat.EVENTS: self._events,
            RecordFormat.FIRST_DIVERGENCE: _divergence,
            RecordFormat.RUN_GRAPH: _graph,
        }

    def inspect(
        self, arguments: InspectRecordArgs, context: ToolContext | None = None
    ) -> dict[str, Any]:
        request = self._request(arguments)
        positive_integer(request.limit, "limit", _NO_LIMIT)
        if not request.root.is_dir() or read_first_envelope(request.root) is None:
            raise ValueError(
                f"{TOOL_NAME_INSPECT_RECORD}: no record at {request.record}"
                + _records_near(request.root)
            )
        read = self._readers.get(request.format)
        if read is None:
            raise ValueError(f"{TOOL_NAME_INSPECT_RECORD}: unknown format {request.format!r}")
        return read(request)

    def _request(self, arguments: InspectRecordArgs) -> _Request:
        wanted = arguments.filter or {}
        if not isinstance(wanted, dict):
            raise ValueError(f"{TOOL_NAME_INSPECT_RECORD}: `filter` must be an object")
        if arguments.continue_from is not None:
            return self._continued(str(arguments.continue_from), arguments.limit)
        return _Request(
            record=str(require_argument(arguments.record, "record", TOOL_NAME_INSPECT_RECORD)),
            format=str(arguments.format),
            wanted=wanted,
            limit=arguments.limit,
            compare_record=arguments.compare_record,
        )

    def _continued(self, continue_from: str, limit: str | SupportsInt | None) -> _Request:
        cursor = verify_cursor(continue_from, self._hmac_key)
        if cursor is None:
            raise ValueError(f"{TOOL_NAME_INSPECT_RECORD}: invalid cursor")
        return _Request(
            record=str(cursor["record"]),
            format=RecordFormat.EVENTS.value,
            wanted=cursor,
            limit=cursor.get("limit") if limit is None else limit,
            next_seq=int(cursor["next_seq"]),
        )

    def _narration(self, request: _Request) -> dict[str, Any]:
        text = "\n".join(str(line) for line in narrate(request.root))
        if count_tokens(text) <= self._token_cap:
            return {"format": request.format, "text": text}
        return {
            "format": request.format,
            "text": text[: self._token_cap * _CHARS_OF_A_TOKEN],
            "has_more": True,
            "note": "truncated to fit token cap; call format='events' with a seq_range to page",
        }

    def _events(self, request: _Request) -> dict[str, Any]:
        found = _wanted_events(request)
        page = self._page(found, positive_integer(request.limit, "limit", _NO_LIMIT))
        answer: dict[str, Any] = {"format": request.format, "events": page, "has_more": False}
        if len(page) < len(found):
            cursor = _cursor(request, next_seq=int(found[len(page)]["seq"]))
            answer.update({"has_more": True, "cursor": sign_cursor(cursor, self._hmac_key)})
        return answer

    def _page(self, found: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
        page: list[dict[str, Any]] = []
        tokens = 0
        for envelope in found[:limit]:
            tokens += count_tokens(str(envelope))
            if page and tokens > self._token_cap:
                break
            page.append(envelope)
        return page


def _summary(request: _Request) -> dict[str, Any]:
    summary = narration_summary(request.root)
    return {
        "format": request.format,
        "finalised": summary.finalised,
        "final_reason": summary.final_reason,
        "total_events": summary.total_events,
        "producers_started": summary.producers_started,
        "producers_completed": summary.producers_completed,
        "producers_cancelled": summary.producers_cancelled,
        "producers_failed": summary.producers_failed,
        "input_build_failures": summary.input_build_failures,
        "application_events": dict(summary.application_events),
    }


def _graph(request: _Request) -> dict[str, Any]:
    graph = run_graph(request.root)
    return {
        "format": request.format,
        "status": graph.status,
        "final_reason": graph.final_reason,
        "producers": [_described(instance) for instance in graph.instances],
    }


def _described(instance: ProducerInstance) -> dict[str, Any]:
    return {
        "kind": instance.kind,
        "instance": instance.instance,
        "status": instance.status,
        "parent": instance.parent,
        "trigger_id": instance.trigger_id,
        "fired_seq": instance.fired_seq,
        "started_seq": instance.started_seq,
        "ended_seq": instance.ended_seq,
        "emitted": list(instance.emitted),
    }


def _divergence(request: _Request) -> dict[str, Any]:
    if not request.compare_record:
        raise ValueError(
            f"{TOOL_NAME_INSPECT_RECORD}: format='first_divergence' requires `compare_record`"
        )
    divergence = first_divergence(request.root, Path(str(request.compare_record)))
    if divergence is None:
        return {"format": request.format, "diverged": False}
    return {
        "format": request.format,
        "diverged": True,
        "seq": divergence.seq,
        "index": divergence.index,
        "kind_a": divergence.kind_a,
        "kind_b": divergence.kind_b,
    }


def _wanted_events(request: _Request) -> list[dict[str, Any]]:
    application = request.wanted.get("application")
    if application is not None and run_name(request.record) != application:
        return []
    envelopes = list(read_record(request.root, resolve_blobs=True))
    return [
        envelope
        for envelope in envelopes
        if int(envelope["seq"]) >= request.next_seq and _is_wanted(envelope, request.wanted)
    ]


def _is_wanted(envelope: dict[str, Any], wanted: dict[str, Any]) -> bool:
    kinds, producer = wanted.get("kinds"), wanted.get("producer")
    if kinds and str(envelope["kind"]) not in set(kinds):
        return False
    if not _is_within(envelope["seq"], wanted.get("seq_range"), int):
        return False
    if producer is not None and (envelope.get("producer") or {}).get("kind") != producer:
        return False
    return _is_within(envelope.get("t"), wanted.get("time_range"), float)


def _is_within(value: float | None, bounds: object, number: Callable[[str | float], float]) -> bool:
    if not isinstance(bounds, list) or len(bounds) != 2:
        return True
    if value is None:
        return False
    low, high = bounds
    return not (number(value) < number(low) or number(value) > number(high))


def _cursor(request: _Request, *, next_seq: int) -> dict[str, Any]:
    wanted = request.wanted
    return {
        "record": request.record,
        "kinds": list(wanted.get("kinds") or []),
        "seq_range": wanted.get("seq_range"),
        "producer": wanted.get("producer"),
        "application": wanted.get("application"),
        "time_range": wanted.get("time_range"),
        "next_seq": next_seq,
        "limit": request.limit,
    }


def _records_near(path: Path) -> str:
    folder = next((folder for folder in (path, *path.parents) if folder.is_dir()), None)
    found = _records_in(folder) if folder is not None else []
    if not found:
        return ""
    where = "it holds" if folder == path else f"the nearest folder that exists, {folder}, holds"
    if len(found) == 1:
        return (
            f"; {where} one record. To read it, call {TOOL_NAME_INSPECT_RECORD} again "
            f"with record={found[0]!r}"
        )
    return (
        f"; {where} {len(found)} records: "
        + ", ".join(found)
        + f". Call {TOOL_NAME_INSPECT_RECORD} again with record set to the one you meant"
    )


def _records_in(folder: Path) -> list[str]:
    try:
        children = sorted(child for child in folder.iterdir() if child.is_dir())
    except OSError:
        return []
    records = (str(child) for child in children[:_NEAR_ENTRIES_READ] if _holds_a_record(child))
    return list(islice(records, _NEAR_RECORDS_SHOWN))


def _holds_a_record(folder: Path) -> bool:
    try:
        return read_first_envelope(folder) is not None
    except (OSError, ValueError):
        return False


def make_inspect_record(
    *,
    hmac_key: bytes | None = None,
    driver_context_tokens: int | None = None,
) -> Tool:
    key = hmac_key if hmac_key is not None else os.urandom(32)
    inspector = _RecordInspector(key, cap_tokens(driver_context_tokens))
    return Tool(
        name=TOOL_NAME_INSPECT_RECORD,
        describe=(
            f"{TOOL_NAME_INSPECT_RECORD}(record, "
            "format?=summary|narrate|events|first_divergence|run_graph, "
            "filter?={kinds,seq_range,producer,application,time_range}, continue_from?) -> "
            "{format, ..., has_more?, cursor?}"
        ),
        deterministic=False,
        run=inspector.inspect,
        schema=INSPECT_RECORD_SCHEMA,
        args_type=InspectRecordArgs,
    )
```

`InspectRecordArgs`, the rest of the schema, `cap_tokens`, `sign_cursor` and `verify_cursor` stay as they are.

**`tests/substrate_tools/test_inspect_record.py`**, line 282, the last of the file. Old:

```python
    assert str(none.value) == f"inspect_record: no record at {tmp_path / 'workspace'}"
```

New:

```python
    assert str(none.value) == f"inspect_record: no record at {tmp_path / 'workspace'}"


def test_a_range_of_times_that_holds_nan_leaves_no_event_out(record: Path) -> None:
    tool = make_inspect_record()
    nan = float("nan")

    every = run_decoded(tool, [{"record": str(record), "format": "events"}])
    kept = run_decoded(
        tool, [{"record": str(record), "format": "events", "filter": {"time_range": [nan, nan]}}]
    )

    assert kept["events"] == every["events"]
```

### Content assertions

- `sh -c '! grep -n "NamedTuple" src/substrate_tools/record_tools.py'`
- `sh -c '! grep -nE "_inspect_record_impl|_filter_events|if format_name" src/substrate_tools/record_tools.py'`
- `uv run --locked --extra dev --python 3.12 python -c 'from substrate_tools.record_tools import INSPECT_RECORD_SCHEMA as schema; assert schema["properties"]["format"] == {"type": "string", "enum": ["summary", "narrate", "events", "first_divergence", "run_graph"]}'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_tools/record_tools.py tests/substrate_tools/test_inspect_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904 src/substrate_tools/record_tools.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_tools/record_tools.py tests/substrate_tools/test_inspect_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_tools` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools/test_inspect_record.py tests/test_structure.py` returns 0

## observation contract

None; the tests read a real record in each format, page by page, and the group `app-imports` runs the pinned table of substrate-ui on the same tool.

## rules

- 13: interchangeable readers are a Strategy, and in Python a table of functions.
- 14: one function reads what is asked, one refuses a place without a record, and each reader writes one format.
- 15: the key and the cap are the state of `_RecordInspector`, and the methods that need them are its own.
- 16: the five formats are an `Enum`, and the schema reads it.

## done criteria

No function of the module holds a test on the format.

## notes

Build correction (E5, 2026-12-20): `_Request` shows its constructor under rule 15 and keeps its fields read-only, with the same defaults. Its callers use no tuple operations. The limit's annotation, including `_continued`'s parameter, matches the existing `positive_integer` signature (`str | SupportsInt | None`); no check or conversion is added at construction. `compare_record` remains an unvalidated `object`, interpreted by its existing reader. If the earlier version of this card is already built, apply only this class replacement, change its typing import from `Any, NamedTuple` to `Any, SupportsInt`, and change `_continued`'s limit annotation as written above. Preserve later edits and tests, and run this card's assertions and commands before committing the correction. The first constructor correction failed mypy because it used `object` for the limit; this correction uses the helper's actual declared interface.

What a model sends in `filter` is kept as it came, and each value is read where it is compared: a range that is no pair is passed over, and a bound may be a number in a string. A type that refused such a value at the door would answer a call differently.

A model's arguments may hold NaN, which the JSON reader of Python takes. No number is less or greater than NaN, so such a bound leaves no event out, as today. `_is_within` therefore asks whether a value is outside the bounds; a chain of `<=` would answer no for every event. The new test holds this.

The limit is checked for every format, as it was, and read again by the reader of events.

A cursor holds the five values of the filter under the same names, so `_is_wanted` reads it as it reads a filter.

A record's seqs begin at 0, so "from 0 on" is the whole record, where the old code had a mark of its own for it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
