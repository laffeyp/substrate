---
id: 641
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 641 — the fields of a session are a table of edits

*Committed in substrate-ui.*

## scope

In `backend/sessions/routes_edit.py` a change to a session is a class with one method for each field, and one table says which fields a person may change, in which order, and by which method. The list of the fields that may be changed and the chain of branches that handled them are that table. A new test pins every refusal, and the fault of a write that fails.

## prerequisites

- 419, 427, 428 (change the imports)
- 569, 570 (change `set_name` and `manifest_edits.py`)
- 601 (`tests/test_observation_tool.py` and the parity test name `backend/`)
- 617, 618 (an app always has its sessions, and so has the fixture's)
- 640 (changes the two baselines)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `backend/sessions/routes_edit.py`, as card 570 leaves it
- `topologies/session/session_management/session_catalog/manifest_edits.py`, `catalog.py`, `exceptions.py`
- `topologies/session/prompt_assembly/guidance_bundles/guidance_level.py`, `exceptions.py`
- `backend/trace.py`, `call_site`
- `tests/test_session_patch_fields_parity_162.py`, `tests/test_observation_tool.py`, `tests/test_server_session_tags.py`

## signal contract

### Emits

- none — behavior-preserving. `SESSION_EDITED` names the fields that changed, however the request ended; `SESSION_DELETED` is written once for each session that went.

### Consumes

- the files under `context_files`

### Invariants

- Every refusal keeps its code and its text, and names `session_patch` as its cause.
- A `ValueError` raised while the driver, the name, the tools, the text of each turn or the language is written is a fault, 500 and `SERVER_FAULTED`. One raised while the bundle, the guidance, the controls or the driver's settings are written is a refusal, 400.
- The fields are changed in the order of today: the driver, the name, the tools, the text of each turn, the bundle, the guidance, the language, the controls, the driver's settings. Each change is written before the next field is checked, so a later refusal leaves the earlier changes.
- The level `auto` and the driver's settings are read against the driver the same request has set.
- A field of the session that may not be changed yet is refused before an unknown one, and both before any change.

## artifact contract

### Files created

- `tests/test_patch_refusals.py`

### Files modified

- `backend/sessions/routes_edit.py`, whole
- `tests/test_session_patch_fields_parity_162.py`, whole
- `scripts/baselines/names.json`, `scripts/complexity_baseline.json`
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`tests/test_patch_refusals.py`**, new. It is made and run first, on the code of today:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What a change to a session answers when it cannot be made, text by text, and what it leaves."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import pytest
from _serving import call, serving

import server

NO_SYSTEM_FLAG = (
    "driver_params.cache_layout needs a driver with a system channel flag; 'deterministic' has none"
)


@pytest.fixture
def base(app: server.App) -> Iterator[str]:
    with serving(app) as url:
        yield f"{url}/api/session"


def _created(base: str, name: str) -> str:
    return str(call("POST", base, {"name": name})[1]["session_id"])


@pytest.mark.parametrize(
    ("body", "refusal"),
    [
        (
            {"seed": "a", "workspace": "b", "colour": "c", "driver": 5},
            "fields ['seed', 'workspace'] are not PATCH-able yet; "
            "SessionManifest schema growth needed (piece-B follow-up)",
        ),
        ({"colour": "c", "age": 1, "driver": 5}, "unknown PATCH fields: ['age', 'colour']"),
        ({}, "PATCH body has no mutable fields"),
        ({"driver": ""}, "driver must be a non-empty string"),
        ({"name": 5, "tools": 5}, "name must be a non-empty string"),
        ({"tools": ["bash", ""], "per_turn": 5}, "tools must be a list of non-empty strings"),
        ({"tools": None}, "tools must be a list of non-empty strings"),
        ({"per_turn": 5, "bundle": 5}, "per_turn must be a string or null; got int"),
        ({"bundle": 5, "guidance": 5}, "bundle must be a string or null; got int"),
        ({"guidance": "", "language": 5}, "guidance must be a level name; got ''"),
        (
            {"guidance": "loud"},
            "unknown guidance level 'loud'; one of auto, harness, low, medium, high",
        ),
        ({"language": 1, "length": 5}, "language must be a boolean"),
        ({"tone": 5, "length": []}, "length must be a string or null; got list"),
        ({"handoff": 5, "driver_params": 5}, "handoff must be a string or null; got int"),
        ({"length": "endless"}, "length must be one of ['terse', 'normal', 'full']; got 'endless'"),
        ({"driver_params": 5}, "driver_params must be an object or null; got int"),
        ({"driver_params": {"cache_layout": True}}, NO_SYSTEM_FLAG),
        (
            {"driver_params": {"think": 1}},
            "driver_params: driver_params.think must be a bool; got int",
        ),
    ],
)
def test_a_change_names_what_it_cannot_take(base: str, body: dict[str, Any], refusal: str) -> None:
    session = f"{base}/{_created(base, 'one')}"
    before = call("GET", session)[1]
    assert call("PATCH", session, body) == (400, {"error": refusal})
    assert call("GET", session)[1] == before


def test_an_unknown_bundle_is_named(base: str) -> None:
    status, answer = call("PATCH", f"{base}/{_created(base, 'one')}", {"bundle": "absent"})
    assert status == 400
    assert answer["error"].startswith("unknown bundle 'absent': ")


def test_a_taken_name_names_the_session_that_has_it(base: str) -> None:
    holder, other = _created(base, "held"), _created(base, "other")
    assert call("PATCH", f"{base}/{other}", {"name": "held"}) == (
        409,
        {"error": "name already taken", "existing_session_id": holder},
    )


def test_a_later_refusal_leaves_the_earlier_changes(base: str) -> None:
    session = f"{base}/{_created(base, 'one')}"
    body = {"language": 5, "tools": ["bash"], "driver": "claude", "length": "terse"}
    assert call("PATCH", session, body) == (400, {"error": "language must be a boolean"})
    kept = call("GET", session)[1]
    assert (kept["driver"], kept["tools"], kept["length"]) == ("claude", ["bash"], None)


def test_the_settings_are_read_against_the_driver_of_the_same_request(base: str) -> None:
    session = f"{base}/{_created(base, 'one')}"
    body = {"driver_params": {"cache_layout": True}, "driver": "claude"}
    status, answer = call("PATCH", session, body)
    assert (status, answer["driver_params"]) == (200, {"cache_layout": True})


def test_names_that_cannot_be_read_are_a_fault_and_no_refusal(app: server.App, base: str) -> None:
    session = f"{base}/{_created(base, 'one')}"
    (app.sessions.base / "by-name.json").write_bytes(b'{"one": "\xff"}')
    status, answer = call("PATCH", session, {"name": "two"})
    assert status == 500
    assert answer["error"].startswith("UnicodeDecodeError: ")
```

```
uv run --project . python -m pytest tests/test_patch_refusals.py -q -p no:cacheprovider
```

2. **`tests/test_session_patch_fields_parity_162.py`**, the whole file. It read the list and the branches from the text of the module, and both are gone (C12). It asks the same of the route: each field that may be changed is changed. It passes on the code of today. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Each field of a session that a person may change is taken by the route and is changed by it. A
field the route took as known and did not handle, or handled and did not know, fails here."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from _serving import call, serving

import server


@pytest.fixture
def base(app: server.App) -> Iterator[str]:
    with serving(app) as url:
        yield f"{url}/api/session"


@pytest.mark.parametrize(
    ("field", "value", "attribute", "kept"),
    [
        ("driver", "claude", "driver", "claude"),
        ("name", "renamed", "name", "renamed"),
        ("tools", ["bash"], "tools", ("bash",)),
        ("per_turn", "be brief", "per_turn", "be brief"),
        ("bundle", "harness", "bundle", "harness"),
        ("guidance", "low", "bundle", "standard-low"),
        ("language", False, "language", False),
        ("length", "terse", "length", "terse"),
        ("tone", "blunt", "tone", "blunt"),
        ("handoff", "rare", "handoff", "rare"),
        ("driver_params", {"max_tokens": 5}, "driver_params", {"max_tokens": 5}),
    ],
)
def test_every_handled_field_is_patchable_and_every_patchable_field_is_handled(
    app: server.App, base: str, field: str, value: object, attribute: str, kept: object
) -> None:
    session_id = call("POST", base, {"bundle": None})[1]["session_id"]
    before = app.sessions.catalog.get(session_id)
    status, answer = call("PATCH", f"{base}/{session_id}", {field: value})
    assert status == 200, answer
    after = app.sessions.catalog.get(session_id)
    assert getattr(before, attribute) != kept
    assert getattr(after, attribute) == kept
```

3. **`backend/sessions/routes_edit.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Editing a session: a change to its name, controls, driver or tools, and its deletion."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from signals_gen import Signal

from backend.exchange import Exchange
from backend.trace import TRACE
from topologies.session.model_drivers.cli_versions import cache_layout_refusal
from topologies.session.model_drivers.ollama_probe import OllamaProbe
from topologies.session.prompt_assembly.guidance_bundles.exceptions import BundleNotFoundError
from topologies.session.prompt_assembly.guidance_bundles.guidance_level import (
    GuidanceLevel,
    guidance_bundle,
    guidance_level,
)
from topologies.session.session_management.session_catalog.exceptions import NameCollisionError
from topologies.session.session_management.session_catalog.manifest import SessionManifest
from topologies.session.session_management.sessions import Sessions
from topologies.session.session_vocabulary.controls import Control

_EDITABLE_ATTRIBUTES = (
    "bundle",
    "driver",
    "driver_params",
    "handoff",
    "language",
    "length",
    "name",
    "per_turn",
    "tone",
    "tools",
)


def _report_edit(session_id: str, before: SessionManifest, after: SessionManifest) -> None:
    changed = [
        name for name in _EDITABLE_ATTRIBUTES if getattr(before, name) != getattr(after, name)
    ]
    if changed:
        TRACE.emit(Signal.SESSION_EDITED, {"session_id": session_id, "fields": changed})


def session_delete(exchange: Exchange, session_id: str) -> None:
    try:
        removed = exchange.app.sessions.ending.delete_with_descendants(session_id)
    except KeyError:
        exchange.error(404, f"unknown session_id {session_id!r}")
        return
    for removed_id in removed:
        TRACE.emit(
            Signal.SESSION_DELETED,
            {"session_id": removed_id, "descendant": removed_id != session_id},
        )
    exchange.send_response(204)
    exchange.send_header("Content-Length", "0")
    exchange.end_headers()


def session_patch_and_report(exchange: Exchange, session_id: str) -> None:
    catalog = exchange.app.sessions.catalog
    before = catalog.get(session_id)
    try:
        session_patch(exchange, session_id)
    finally:
        after = catalog.get(session_id)
        if before is not None and after is not None:
            _report_edit(session_id, before, after)


def _text_refusal(field: str, value: object) -> str | None:
    if value is None or isinstance(value, str):
        return None
    return f"{field} must be a string or null; got {type(value).__name__}"


class _Change:
    def __init__(
        self,
        sessions: Sessions,
        probe: OllamaProbe,
        manifest: SessionManifest,
        body: dict[str, Any],
    ) -> None:
        self._catalog = sessions.catalog
        self._edits = sessions.manifest_edits
        self._probe = probe
        self._body = body
        self._session_id = manifest.session_id
        self.manifest = manifest

    def change_driver(self) -> str | None:
        driver = self._body["driver"]
        if not isinstance(driver, str) or not driver:
            return "driver must be a non-empty string"
        self.manifest = self._edits.set_driver(self._session_id, driver)
        return None

    def change_name(self) -> str | None:
        name = self._body["name"]
        if not isinstance(name, str) or not name:
            return "name must be a non-empty string"
        self.manifest = self._catalog.set_name(self._session_id, name)
        return None

    def change_tools(self) -> str | None:
        tools = self._body["tools"]
        if not isinstance(tools, list) or not all(isinstance(tool, str) and tool for tool in tools):
            return "tools must be a list of non-empty strings"
        self.manifest = self._edits.set_tools(self._session_id, tuple(tools) or None)
        return None

    def change_per_turn(self) -> str | None:
        text = self._body["per_turn"]
        refusal = _text_refusal("per_turn", text)
        if refusal is None:
            self.manifest = self._edits.set_per_turn(self._session_id, text or "")
        return refusal

    def change_bundle(self) -> str | None:
        bundle = self._body["bundle"] or None
        refusal = _text_refusal("bundle", self._body["bundle"])
        if refusal is not None:
            return refusal
        try:
            self.manifest = self._edits.set_bundle(self._session_id, bundle)
        except BundleNotFoundError as exc:
            return f"unknown bundle {bundle!r}: {exc}"
        except ValueError as exc:
            return str(exc)
        return None

    def change_guidance(self) -> str | None:
        asked = self._body["guidance"]
        if not isinstance(asked, str) or not asked:
            return f"guidance must be a level name; got {asked!r}"
        try:
            level = self._level_of_the_model() if asked == "auto" else asked
            self.manifest = self._edits.set_bundle(self._session_id, guidance_bundle(level))
        except ValueError:
            levels = ", ".join(["auto", *GuidanceLevel])
            return f"unknown guidance level {asked!r}; one of {levels}"
        return None

    def _level_of_the_model(self) -> GuidanceLevel:
        return guidance_level(self._probe.model_class(self.manifest.driver))

    def change_language(self) -> str | None:
        language = self._body["language"]
        if not isinstance(language, bool):
            return "language must be a boolean"
        self.manifest = self._edits.set_language(self._session_id, language=language)
        return None

    def change_controls(self) -> str | None:
        positions = {
            Control.LENGTH: self.manifest.length,
            Control.TONE: self.manifest.tone,
            Control.HANDOFF: self.manifest.handoff,
        }
        for control in Control:
            if control not in self._body:
                continue
            refusal = _text_refusal(control, self._body[control])
            if refusal is not None:
                return refusal
            positions[control] = self._body[control] or None
        try:
            self.manifest = self._edits.set_controls(
                self._session_id,
                length=positions[Control.LENGTH],
                tone=positions[Control.TONE],
                handoff=positions[Control.HANDOFF],
            )
        except ValueError as exc:
            return str(exc)
        return None

    def change_driver_settings(self) -> str | None:
        settings = self._body["driver_params"]
        if settings is not None and not isinstance(settings, dict):
            return f"driver_params must be an object or null; got {type(settings).__name__}"
        refusal = cache_layout_refusal(self.manifest.driver, settings)
        if refusal is not None:
            return refusal
        try:
            self.manifest = self._edits.set_driver_params(self._session_id, settings or None)
        except ValueError as exc:
            return f"driver_params: {exc}"
        return None


_CHANGES: tuple[tuple[tuple[str, ...], Callable[[_Change], str | None]], ...] = (
    (("driver",), _Change.change_driver),
    (("name",), _Change.change_name),
    (("tools",), _Change.change_tools),
    (("per_turn",), _Change.change_per_turn),
    (("bundle",), _Change.change_bundle),
    (("guidance",), _Change.change_guidance),
    (("language",), _Change.change_language),
    (tuple(Control), _Change.change_controls),
    (("driver_params",), _Change.change_driver_settings),
)
_CHANGEABLE = frozenset(field for fields, _change in _CHANGES for field in fields)
_NOT_YET_CHANGEABLE = frozenset({"workspace", "workspace_shape", "seed"})


def _check_fields(body: dict[str, Any]) -> None:
    deferred = body.keys() & _NOT_YET_CHANGEABLE
    if deferred:
        raise ValueError(
            f"fields {sorted(deferred)} are not PATCH-able yet; "
            "SessionManifest schema growth needed (piece-B follow-up)"
        )
    unknown = body.keys() - _CHANGEABLE
    if unknown:
        raise ValueError(f"unknown PATCH fields: {sorted(unknown)}")
    if not body:
        raise ValueError("PATCH body has no mutable fields")


def _make(change: _Change, body: dict[str, Any]) -> str | None:
    for fields, apply in _CHANGES:
        if body.keys().isdisjoint(fields):
            continue
        refusal = apply(change)
        if refusal is not None:
            return refusal
    return None


def _answer(manifest: SessionManifest) -> dict[str, object]:
    return {
        "session_id": manifest.session_id,
        "name": manifest.name,
        "driver": manifest.driver,
        "workspace": manifest.workspace,
        "workspace_shape": manifest.workspace_shape,
        "bundle": manifest.bundle,
        Control.LENGTH: manifest.length,
        Control.TONE: manifest.tone,
        Control.HANDOFF: manifest.handoff,
        "driver_params": manifest.driver_params,
        "record": manifest.record_root,
        "status": manifest.status,
    }


def session_patch(exchange: Exchange, session_id: str) -> None:
    sessions = exchange.app.sessions
    manifest = sessions.catalog.get(session_id)
    if manifest is None:
        exchange.error(404, f"unknown session_id {session_id!r}")
        return
    try:
        body = exchange.read_json_body()
        _check_fields(body)
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    change = _Change(sessions, exchange.app.ollama_probe, manifest, body)
    try:
        refusal = _make(change, body)
    except NameCollisionError as exc:
        taken = {"error": "name already taken", "existing_session_id": exc.existing_session_id}
        exchange.json(taken, 409)
        return
    if refusal is not None:
        exchange.error(400, refusal)
        return
    exchange.json(_answer(change.manifest))
```

4. The baselines:

```
perl -ni -e 'print unless m{"substrate-ui/backend/sessions/routes_edit\.py"}' scripts/baselines/names.json
uv run --project . python scripts/check_complexity.py --prune
```

5. **`WORKING_AGREEMENT.md`**, the row of `backend/sessions/routes_edit.py`. Old:

```
`tests/test_session_patch_fields_parity_162.py` reads `session_patch`'s text from this file.
```

New:

```
`_CHANGES` is the one list of the fields that may be changed, in their order, each with the method of `_Change` that checks and writes it.
```

### Content assertions

- `grep -q 'unknown PATCH fields' backend/sessions/routes_edit.py`
- `sh -c '! grep -nE "_PATCHABLE|_NOT_YET = " backend/sessions/routes_edit.py'`
- `sh -c '! grep -n "routes_edit.py" scripts/complexity_baseline.json scripts/baselines/names.json'`

### Command exit codes

- `uv run --project . ruff check backend/sessions tests/test_patch_refusals.py tests/test_session_patch_fields_parity_162.py` returns 0
- `uv run --project . ruff format --check backend/sessions tests/test_patch_refusals.py tests/test_session_patch_fields_parity_162.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 backend/sessions/routes_edit.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/sessions/routes_edit.py tests/test_patch_refusals.py tests/test_session_patch_fields_parity_162.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_patch_refusals.py tests/test_session_patch_fields_parity_162.py tests/test_server_session_patch.py tests/test_server_session_patch_bundle.py tests/test_server_session_patch_guidance_161.py tests/test_server_session_patch_per_turn.py tests/test_server_session_patch_tools.py tests/test_server_session_driver_params.py tests/test_server_session_delete.py tests/test_session_composite_cascade_delete_225b.py tests/test_server_session_tags.py tests/test_server_security_boundary_110.py tests/test_observation_tool.py tests/test_handler_dispatch.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_observation_tool.py` plays a session against the server as a process, and finds the change it plants in the text `unknown PATCH fields`. `test_server_session_tags.py` reads the trace of a change that is refused halfway.

## rules

- 13: the fields, their order and their methods are one table. The two lists that had to agree are gone.
- 15: a `_Change` holds the session as it stands after each field, so the next one is read against it.
- 11 and 14: each field has its method, and the route its guards.
- 19: a `ValueError` is caught around the writes that refuse with one, and nowhere else.
- 12: a change gives its refusal as text or `None`, as `cache_layout_refusal` does.

## done criteria

A field that may be changed is added in one place, and `session_patch` is under the limit of 10.

## notes

The parity test was written when a branch for `guidance` stood without its entry in the allowed list. With one table the two cannot part, and the test now asks each field of the route.

A change that raised `ValueError` for a refusal could not be told from a write that failed with one. So a change gives its refusal back, and what a write raises goes on to the handler.

Both routes answered 503 for an app without sessions. Card 618 makes the sessions with the app, so the branches go.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file and its tests, with what names them.
