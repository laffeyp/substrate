---
id: 642
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 642 — the record routes read, then answer

*Committed in substrate-ui.*

## scope

In `backend/runs/routes_records.py` the row of an assay, the report of an assay, the whole of a record and the question which runs may go are a function each, and a route calls them and answers. The imports stand at the top. A new test pins the answers no test held.

## prerequisites

- 419, 445 (change the imports and `record_get`)
- 618 (`App()` is complete)
- 641 (changes `scripts/baselines/names.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `backend/runs/routes_records.py`, as card 445 leaves it
- `backend/app_state.py`, `assay_cache`
- `topologies/session/session_records/views.py`, `catalog.py`, `damage.py`
- `tests/test_assay_report_route.py`, `tests/test_api_record_projection.py`, `tests/test_server.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each of the nine routes keeps its answer, its codes and its texts.
- A cells file that cannot be read stands in the list of assays with no figures.
- The clearing of the runs removes a record whose name opens with one of `SESSION_PREFIXES` and whose run is not live, and nothing else. It asks whether a run is live just before it removes it.
- An assay's report is read again when its file has changed.

## artifact contract

### Files created

- `tests/test_record_routes.py`

### Files modified

- `backend/runs/routes_records.py`, whole
- `scripts/baselines/names.json`; `WORKING_AGREEMENT.md`, one row

### Edits

1. **`tests/test_record_routes.py`**, new. It is made and run first, on the code of today:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What the record routes answer to a name they do not know, and how the assays are listed."""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from _serving import call, serving

import server


@pytest.fixture
def base() -> Iterator[str]:
    with serving(server.App()) as url:
        yield url


@pytest.fixture
def record(base: str, tmp_path: Path) -> str:
    asked = {"driver": "deterministic", "workspace": str(tmp_path / "workspace")}
    session_id = str(call("POST", f"{base}/api/session", asked)[1]["session_id"])
    assert call("POST", f"{base}/api/session/{session_id}/turn", {"text": "hello"})[0] == 200
    return session_id


def test_a_record_is_given_whole_by_its_name(base: str, record: str) -> None:
    status, answer = call("GET", f"{base}/api/records/{record}")
    assert status == 200
    assert list(answer) == ["name", "status", "events", "manifest"]
    assert answer["name"] == record
    assert answer["manifest"] == answer["events"][0]["payload"]["topology"]


def test_a_record_and_its_parts_are_refused_by_name(base: str, record: str) -> None:
    records = f"{base}/api/records"
    assert call("GET", f"{records}/absent") == (404, {"error": "no record 'absent'"})
    for part in ("colour", "explain"):
        refusal = {"error": f"unknown projection {part!r}"}
        assert call("GET", f"{records}/{record}/{part}") == (404, refusal)
    status, answer = call("GET", f"{records}/{record}/explain/nobody")
    assert status == 404 and "nobody" in answer["error"]
    assert call("GET", f"{base}/api/diff?a={record}&b=absent") == (
        404,
        {"error": f"unknown record(s): {record!r} / 'absent'"},
    )


def test_a_records_run_graph_says_whether_it_is_live(base: str, record: str) -> None:
    status, graph = call("GET", f"{base}/api/records/{record}/run_graph")
    assert (status, graph["live"]) == (200, False)


def test_the_assays_are_listed_and_a_broken_one_has_no_figures(
    base: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    figures: dict[str, Any] = {
        "config_fp": "f1",
        "strong_model": "large",
        "weak_models": ["small"],
        "margin": 0.1,
        "trials": 3,
    }
    (tmp_path / "good.meta.json").write_text(json.dumps(figures))
    (tmp_path / "good.jsonl").write_text('{"arm": "b"}\n{"arm": "a"}\n{"arm": "b"}\n')
    (tmp_path / "broken.jsonl").write_text("not json\n")
    monkeypatch.setenv("BENCH_RESULTS", str(tmp_path))
    status, [broken, good] = call("GET", f"{base}/api/assays")
    assert status == 200
    assert good == {
        "name": "good",
        "fingerprint": "f1",
        "strong_model": "large",
        "weak_models": ["small"],
        "margin": 0.1,
        "trials": 3,
        "n_cells": 3,
        "arms": ["a", "b"],
    }
    assert broken["name"] == "broken"
    assert (broken["n_cells"], broken["arms"], broken["fingerprint"]) == (0, [], None)


def test_there_are_no_assays_without_their_folder(
    base: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("BENCH_RESULTS", str(tmp_path / "absent"))
    assert call("GET", f"{base}/api/assays") == (200, [])
    assert call("GET", f"{base}/api/assay/x") == (404, {"error": "no assay 'x'"})
```

```
uv run --project . python -m pytest tests/test_record_routes.py -q -p no:cacheprovider
```

2. **`backend/runs/routes_records.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The record routes: the list and the reads, diffs, bundles, assays, and the runs cleared."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import parse_qs, urlparse

import msgspec
from substrate import (
    RUN_STARTED,
    CRCMismatchError,
    ProducerNotFoundError,
    RecordGapError,
    SequenceOutOfRangeError,
    describe_error,
    explain_producer,
    first_divergence,
    run_graph,
    trace_ancestry,
)
from substrate_assays.assay_format import read_meta, read_report, read_rows, report_path

from backend.exchange import Exchange
from backend.paths import bench_results
from topologies.session.prompt_assembly.guidance_bundles.bundles import bundles_index
from topologies.session.session_management import state_folders
from topologies.session.session_records.catalog import SAFE_RECORD_NAME, SESSION_PREFIXES
from topologies.session.session_records.damage import PLAIN_RECORD, damage_words
from topologies.session.session_records.views import PROJECTIONS, read_events_for
from topologies.session.workspace_access.git_rules import session_worktree_diff

if TYPE_CHECKING:
    from backend.app_state import App

_YES_WORDS = ("1", "true", "yes")


def _asked(exchange: Exchange, key: str) -> str:
    return parse_qs(urlparse(exchange.path).query).get(key, [""])[0]


def _assay_row(cells: Path) -> dict[str, object]:
    try:
        meta, rows = read_meta(cells), read_rows(cells)
    except (OSError, ValueError):
        meta, rows = {}, []
    return {
        "name": cells.stem,
        "fingerprint": meta.get("config_fp"),
        "strong_model": meta.get("strong_model"),
        "weak_models": meta.get("weak_models"),
        "margin": meta.get("margin"),
        "trials": meta.get("trials"),
        "n_cells": len(rows),
        "arms": sorted({str(row.get("arm")) for row in rows}),
    }


def _assay_report(app: App, name: str) -> dict[str, object] | None:
    cells = bench_results() / f"{name}.jsonl"
    if not SAFE_RECORD_NAME.match(name) or not cells.exists() or not report_path(cells).exists():
        return None
    modified = report_path(cells).stat().st_mtime
    known_modified, known = app.assay_cache.get(name, (None, None))
    if known_modified == modified:
        return known
    stored = read_report(cells)
    if stored is None:
        return None
    report: dict[str, object] = {
        "name": name,
        "meta": stored["meta"],
        "report": stored["report"],
    }
    app.assay_cache[name] = (modified, report)
    return report


def _may_go(app: App, record: Path) -> bool:
    return record.stem.startswith(SESSION_PREFIXES) and not app.one_shot_runs.is_live(record.stem)


def _remove(record: Path) -> bool:
    try:
        shutil.rmtree(record)
    except OSError:
        return False
    return True


def runs_clear(exchange: Exchange) -> None:
    records = sorted(state_folders.runs_dir().glob("*.record"))
    removed = sum(_remove(record) for record in records if _may_go(exchange.app, record))
    exchange.json({"removed": removed, "kept": len(records) - removed})


def _whole_record(name: str, events: list[dict[str, Any]]) -> dict[str, object]:
    starts = (event for event in events if event.get("kind") == RUN_STARTED)
    started = next(starts, {}).get("payload") or {}
    return {
        "name": name,
        "status": run_graph(events).status,
        "events": events,
        "manifest": started.get("topology"),
    }


def record_get(exchange: Exchange, rest: str) -> None:
    name, *parts = rest.split("/")
    record = exchange.app.records.record_path(name)
    if record is None:
        exchange.error(404, f"no record {name!r}")
        return
    projection = parts[0] if parts else ""
    try:
        events = read_events_for(projection, record)
    except (RecordGapError, CRCMismatchError) as exc:
        exchange.record_torn(damage_words(exc, PLAIN_RECORD))
        return
    if not parts:
        exchange.json(_whole_record(name, events))
        return
    if projection == "explain" and len(parts) > 1:
        _explain(exchange, events, parts[1])
        return
    project = PROJECTIONS.get(projection)
    if project is None:
        exchange.error(404, f"unknown projection {projection!r}")
        return
    answer = project(events)
    if projection == "run_graph" and isinstance(answer, dict):
        answer["live"] = exchange.app.one_shot_runs.is_live(name)
    exchange.json(answer)


def records_diff(exchange: Exchange, query: dict[str, list[str]]) -> None:
    one, other = query.get("a", [""])[0], query.get("b", [""])[0]
    records = exchange.app.records
    one_record, other_record = records.record_path(one), records.record_path(other)
    if one_record is None or other_record is None:
        exchange.error(404, f"unknown record(s): {one!r} / {other!r}")
        return
    divergence = first_divergence(one_record, other_record)
    if divergence is None:
        exchange.json({"a": one, "b": other, "equivalent": True})
        return
    found = msgspec.to_builtins(divergence)
    exchange.json({"a": one, "b": other, "equivalent": False, "divergence": found})


def _explain(exchange: Exchange, events: list[dict[str, Any]], producer: str) -> None:
    try:
        explanation = explain_producer(events, producer)
        ancestry = trace_ancestry(events, producer)
    except (ProducerNotFoundError, SequenceOutOfRangeError) as exc:
        exchange.error(404, str(exc))
        return
    exchange.json(
        {
            "explanation": msgspec.to_builtins(explanation),
            "ancestry": [msgspec.to_builtins(step) for step in ancestry],
        }
    )


def records_list(exchange: Exchange) -> None:
    exclude_sessions = _asked(exchange, "exclude_sessions").lower() in _YES_WORDS
    exchange.json(exchange.app.records.records_index(exclude_sessions=exclude_sessions))


def bundles_list(exchange: Exchange) -> None:
    exchange.json(bundles_index())


def worktree_diff_get(exchange: Exchange) -> None:
    try:
        exchange.json(session_worktree_diff(Path(_asked(exchange, "path"))))
    except Exception as exc:  # noqa: BLE001 — whatever git or the folder raises is the answer's text
        exchange.json({"error": describe_error(exc), "diff": "", "files": []})


def assays_list(exchange: Exchange) -> None:
    exchange.json([_assay_row(cells) for cells in sorted(bench_results().glob("*.jsonl"))])


def assay_get(exchange: Exchange, name: str) -> None:
    report = _assay_report(exchange.app, name)
    if report is None:
        exchange.json({"error": f"no assay {name!r}"}, 404)
        return
    exchange.json(report)


def child_name_get(exchange: Exchange) -> None:
    exchange.json({"name": exchange.app.records.resolve_child_name(_asked(exchange, "path"))})
```

3. The baseline:

```
perl -ni -e 'print unless m{"substrate-ui/backend/runs/routes_records\.py"}' scripts/baselines/names.json
```

4. **`WORKING_AGREEMENT.md`**, the row of `backend/runs/routes_records.py`. Old:

```
`_assays_index` and `_assay_report` (cached by name and file mtime) serve the two assay routes.
```

New:

```
`_assay_row` and `_assay_report` (cached by name and file mtime) serve the two assay routes.
```

### Content assertions

- `sh -c '! grep -nE "^    from substrate" backend/runs/routes_records.py'`
- `sh -c 'test "$(grep -c "parse_qs(" backend/runs/routes_records.py)" -eq 1'`
- `sh -c '! grep -n "routes_records.py" scripts/baselines/names.json'`

### Command exit codes

- `uv run --project . ruff check backend/runs tests/test_record_routes.py` returns 0
- `uv run --project . ruff format --check backend/runs tests/test_record_routes.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 backend/runs/routes_records.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/runs/routes_records.py tests/test_record_routes.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_record_routes.py tests/test_assay_report_route.py tests/test_api_record_projection.py tests/test_damage_inside_a_record.py tests/test_server_records_bundles.py tests/test_runs_clear_during_start.py tests/test_server.py tests/test_server_signals.py tests/test_server_security_boundary_110.py tests/test_handler_dispatch.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The tests ask each route over a served backend, among them a damaged record and a run that starts while the runs are cleared.

## rules

- 11 and 14: what is read is a function, and the route answers it.
- 9: the imports of the assays stand at the top.
- 19: a cells file that cannot be read raises `OSError` or `ValueError`, and no other error is hidden.
- 21: the new test asks the routes.

## done criteria

No function of the file both builds an answer from a record and decides its code.

## notes

`Path.glob` of a folder that does not exist gives nothing, so the two questions whether the folder is there go.

The new test makes an app of its own, because a session's record is found by its name under the state root, and the app of the fixture keeps its sessions elsewhere.

The report of an assay was either the report or a dict with a key `error`, and the route looked for the key. It is the report or `None`.

`_explain` still answers its own refusal, because the trace's `cause` names the function that answers.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file and its test, with the baseline.
