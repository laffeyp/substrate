---
id: 640
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 640 — a new session is asked for with a type

*Committed in substrate-ui.*

## scope

In `backend/sessions/routes_open.py` the body of a create is read once into a Struct, one function for each field that can be refused. Making the session, with its driver's settings, is a function that takes the session back when the settings are refused. A new test pins every refusal of the body.

## prerequisites

- 419, 428 (change the imports)
- 569, 570 (change `catalog.create` and `set_driver_params`)
- 573 (changes `claude_code_transcript.py`)
- 617, 618 (an app always has its sessions, and so has the fixture's)
- 639 (changes the two baselines)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `backend/sessions/routes_open.py`, as card 428 leaves it
- `topologies/session/session_management/session_catalog/catalog.py`, `manifest_edits.py`, as cards 569 and 570 leave them
- `topologies/session/prompt_assembly/roles.py`, `guidance_bundles/guidance_level.py`
- `topologies/session/workspace_access/folder.py`
- `tests/test_server_session_create.py`, `tests/test_server_session_isolate.py`, `tests/test_server_session_driver_params.py`

## signal contract

### Emits

- none — behavior-preserving. The catalog reports `SESSION_CREATED` as before.

### Consumes

- the files under `context_files`

### Invariants

- Every refusal keeps its code and its text, and the fields are checked in the order of today: the shape, the workspace, its folder, the role, the tools, the driver's settings, the controls, the transcript, the repository.
- A body with no `bundle` takes the bundle of the model's level; a body whose `bundle` is null takes none.
- A session whose settings are refused is deleted before the answer.
- The model is asked for its class only when the body names no bundle.

## artifact contract

### Files created

- `tests/test_create_refusals.py`

### Files modified

- `backend/sessions/routes_open.py`, whole
- `scripts/baselines/names.json`, `scripts/complexity_baseline.json`

### Edits

1. **`tests/test_create_refusals.py`**, new. It is made and run first, on the code of today:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What a create answers to a body it cannot take, text by text, and that it makes no session."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from _serving import call, serving

import server

BAD_TRANSCRIPT = (
    'continue_from must be {"tool": "claude_code", "path": <a Claude Code session file>}'
)
NO_SYSTEM_FLAG = (
    "driver_params.cache_layout needs a driver with a system channel flag; 'deterministic' has none"
)


@pytest.fixture
def base(app: server.App) -> Iterator[str]:
    with serving(app) as url:
        yield url


@pytest.mark.parametrize(
    ("body", "refusal"),
    [
        (
            {"isolate": True, "workspace_shape": "worktree", "workspace": "here"},
            "isolate=true and workspace_shape='worktree' are mutually exclusive; pick one",
        ),
        (
            {"workspace": "here", "tools": 5},
            "workspace must be an absolute path (or start with ~), got 'here'",
        ),
        ({"tools": "bash"}, "tools must be a list of strings; got str"),
        ({"tools": ["bash", 5]}, "tools must be non-empty strings; offending element: 5"),
        (
            {"tools": [""], "driver_params": 5},
            "tools must be non-empty strings; offending element: ''",
        ),
        ({"driver_params": 5}, "driver_params must be an object or absent; got int"),
        ({"driver_params": {"cache_layout": True}, "length": 5}, NO_SYSTEM_FLAG),
        ({"driver_params": {"speed": 1}, "length": 5}, "length must be a string or null; got int"),
        ({"tone": ["warm"]}, "tone must be a string or null; got list"),
        ({"handoff": 1, "continue_from": 5}, "handoff must be a string or null; got int"),
        ({"length": "endless"}, "length must be one of ['terse', 'normal', 'full']; got 'endless'"),
        ({"continue_from": "x"}, BAD_TRANSCRIPT),
        ({"continue_from": {"tool": "codex", "path": "x"}}, BAD_TRANSCRIPT),
        ({"continue_from": {"tool": "claude_code"}, "make_repository": 5}, BAD_TRANSCRIPT),
        ({"make_repository": "yes"}, "make_repository must be a bool; got str"),
    ],
)
def test_a_create_names_what_it_cannot_take(
    app: server.App, base: str, body: dict[str, Any], refusal: str
) -> None:
    assert call("POST", f"{base}/api/session", body) == (400, {"error": refusal})
    assert app.sessions.catalog.list_all() == []


def test_a_create_names_a_folder_it_cannot_make(base: str, tmp_path: Path) -> None:
    (tmp_path / "file").write_text("taken")
    workspace = str(tmp_path / "file")
    status, answer = call("POST", f"{base}/api/session", {"workspace": workspace, "role": "../x"})
    assert status == 400
    assert answer["error"].startswith(f"workspace {workspace!r} is not creatable: ")


def test_a_create_names_a_role_and_a_transcript_it_cannot_read(base: str, tmp_path: Path) -> None:
    status, answer = call("POST", f"{base}/api/session", {"role": "../x", "tools": 5})
    assert status == 400 and answer["error"].startswith("role '../x': ")
    absent = {"tool": "claude_code", "path": str(tmp_path / "absent.jsonl")}
    status, answer = call("POST", f"{base}/api/session", {"continue_from": absent})
    assert status == 400 and answer["error"].startswith("continue_from: ")


def test_a_session_whose_settings_are_refused_is_taken_back(app: server.App, base: str) -> None:
    body = {"name": "kept", "driver_params": {"think": 1}}
    refusal = "driver_params: driver_params.think must be a bool; got int"
    assert call("POST", f"{base}/api/session", body) == (400, {"error": refusal})
    assert app.sessions.catalog.list_all() == []
    assert call("POST", f"{base}/api/session", {"name": "kept"})[0] == 200
```

```
uv run --project . python -m pytest tests/test_create_refusals.py -q -p no:cacheprovider
```

2. **`backend/sessions/routes_open.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Opening a session: the create route, which checks its body and registers the session."""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

from msgspec import Struct
from signals_gen import SessionCreatedContinuedFrom

from backend.exchange import Exchange
from topologies.session.model_drivers.cli_versions import cache_layout_refusal
from topologies.session.model_drivers.ollama_probe import OllamaProbe
from topologies.session.prompt_assembly.guidance_bundles.guidance_level import (
    guidance_bundle,
    guidance_level,
)
from topologies.session.prompt_assembly.roles import resolve_role_prompt
from topologies.session.session_management import state_folders
from topologies.session.session_management.session_catalog.exceptions import NameCollisionError
from topologies.session.session_management.session_catalog.manifest import SessionManifest
from topologies.session.session_management.session_creation.claude_code_transcript import (
    claude_code_continuation,
)
from topologies.session.session_management.sessions import Sessions
from topologies.session.session_vocabulary.controls import Control
from topologies.session.workspace_access.folder import resolve_workspace_argument
from topologies.session.workspace_access.recent_workspaces import remember_workspace


class _AskedSession(Struct, frozen=True, kw_only=True):
    name: str | None
    driver: str
    bundle: str | None
    seed: str
    role: str
    tools: tuple[str, ...] | None
    driver_settings: dict[str, Any] | None
    controls: dict[Control, str | None]
    continued: dict[str, Any] | None
    make_repository: bool


def _asked_workspace(body: dict[str, Any], session_id: str) -> tuple[str, str]:
    shape = str(body.get("workspace_shape") or "flat")
    own_folder = str(state_folders.sessions_base() / session_id / "workspace")
    if body.get("isolate"):
        if shape == "worktree":
            raise ValueError(
                "isolate=true and workspace_shape='worktree' are mutually exclusive; pick one"
            )
        return own_folder, "isolate"
    named = body.get("workspace")
    return resolve_workspace_argument(str(named)) if named else own_folder, shape


def _asked_bundle(body: dict[str, Any], driver: str, probe: OllamaProbe) -> str | None:
    if "bundle" not in body:
        return guidance_bundle(guidance_level(probe.model_class(driver)))
    bundle = body["bundle"]
    return str(bundle) if bundle is not None else None


def _asked_role(body: dict[str, Any], workspace: str) -> str:
    role = str(body.get("role") or "default")
    try:
        resolve_role_prompt(role, repo_root=Path(workspace))
    except Exception as exc:  # noqa: BLE001 — whatever a role's file raises, the client is told
        raise ValueError(f"role {role!r}: {exc}") from exc
    return role


def _asked_tools(body: dict[str, Any]) -> tuple[str, ...] | None:
    tools = body.get("tools")
    if tools is None:
        return None
    if not isinstance(tools, list):
        raise ValueError(f"tools must be a list of strings; got {type(tools).__name__}")
    for tool in tools:
        if not isinstance(tool, str) or not tool:
            raise ValueError(f"tools must be non-empty strings; offending element: {tool!r}")
    return tuple(tools) or None


def _asked_driver_settings(body: dict[str, Any], driver: str) -> dict[str, Any] | None:
    settings = body.get("driver_params")
    if settings is None:
        return None
    if not isinstance(settings, dict):
        raise ValueError(
            f"driver_params must be an object or absent; got {type(settings).__name__}"
        )
    refusal = cache_layout_refusal(driver, settings)
    if refusal:
        raise ValueError(refusal)
    return settings


def _asked_control(body: dict[str, Any], control: Control) -> str | None:
    position = body.get(control)
    if position is not None and not isinstance(position, str):
        raise ValueError(f"{control} must be a string or null; got {type(position).__name__}")
    return position or None


def _asked_continuation(body: dict[str, Any]) -> dict[str, Any] | None:
    asked = body.get("continue_from")
    if asked is None:
        return None
    named = asked if isinstance(asked, dict) else {}
    tool, path = named.get("tool"), named.get("path")
    if tool != SessionCreatedContinuedFrom.CLAUDE_CODE or not isinstance(path, str):
        raise ValueError(
            'continue_from must be {"tool": "claude_code", "path": <a Claude Code session file>}'
        )
    try:
        return claude_code_continuation(Path(path).expanduser())
    except (OSError, ValueError) as exc:
        raise ValueError(f"continue_from: {exc}") from exc


def _asked_make_repository(body: dict[str, Any]) -> bool:
    asked = body.get("make_repository", True)
    if not isinstance(asked, bool):
        raise ValueError(f"make_repository must be a bool; got {type(asked).__name__}")
    return asked


def _asked_session(body: dict[str, Any], workspace: str, probe: OllamaProbe) -> _AskedSession:
    driver = str(body.get("driver") or "deterministic")
    name = body.get("name")
    return _AskedSession(
        name=str(name) if name is not None else None,
        driver=driver,
        bundle=_asked_bundle(body, driver, probe),
        seed=str(body.get("seed_text") or body.get("seed") or ""),
        role=_asked_role(body, workspace),
        tools=_asked_tools(body),
        driver_settings=_asked_driver_settings(body, driver),
        controls={control: _asked_control(body, control) for control in Control},
        continued=_asked_continuation(body),
        make_repository=_asked_make_repository(body),
    )


def _kept_transcript(session_id: str, continued: dict[str, Any] | None) -> str | None:
    if continued is None:
        return None
    target = state_folders.sessions_base() / session_id / "continued_session.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(continued, ensure_ascii=False), encoding="utf-8")
    return str(target)


def _check_driver_settings(
    sessions: Sessions, session_id: str, settings: dict[str, Any] | None
) -> None:
    if settings is None:
        return
    try:
        sessions.manifest_edits.set_driver_params(session_id, settings)
    except ValueError as exc:
        sessions.removal.delete(session_id)
        raise ValueError(f"driver_params: {exc}") from exc


def _answer(manifest: SessionManifest) -> dict[str, object]:
    return {
        "session_id": manifest.session_id,
        "name": manifest.name,
        "record": manifest.record_root,
        "workspace": manifest.workspace,
        "workspace_shape": manifest.workspace_shape,
        "bundle": manifest.bundle,
        Control.LENGTH: manifest.length,
        Control.TONE: manifest.tone,
        Control.HANDOFF: manifest.handoff,
        "role": manifest.role,
        "driver_params": manifest.driver_params,
    }


def session_create(exchange: Exchange) -> None:
    sessions = exchange.app.sessions
    session_id = f"s_{uuid.uuid4().hex[:24]}"
    try:
        body = exchange.read_json_body()
        workspace, workspace_shape = _asked_workspace(body, session_id)
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    try:
        Path(workspace).mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        exchange.error(400, f"workspace {workspace!r} is not creatable: {exc}")
        return
    try:
        asked = _asked_session(body, workspace, exchange.app.ollama_probe)
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    continued_session = _kept_transcript(session_id, asked.continued)
    try:
        manifest = sessions.catalog.create(
            session_id=session_id,
            name=asked.name,
            driver=asked.driver,
            workspace=workspace,
            workspace_shape=workspace_shape,
            bundle=asked.bundle,
            seed=asked.seed,
            role=asked.role,
            tools=asked.tools,
            driver_params=asked.driver_settings,
            length=asked.controls[Control.LENGTH],
            tone=asked.controls[Control.TONE],
            handoff=asked.controls[Control.HANDOFF],
            continued_session=continued_session,
            make_repository=asked.make_repository,
        )
        _check_driver_settings(sessions, session_id, asked.driver_settings)
    except NameCollisionError as exc:
        taken = {"error": "name already taken", "existing_session_id": exc.existing_session_id}
        exchange.json(taken, 409)
        return
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    except Exception as exc:  # noqa: BLE001 — any other fault of a create is a 500 that names its type
        exchange.fault(exc)
        return
    remember_workspace(manifest.workspace)
    exchange.json(_answer(manifest))
```

3. The baselines:

```
perl -ni -e 'print unless m{"substrate-ui/backend/sessions/routes_open\.py"}' scripts/baselines/names.json
uv run --project . python scripts/check_complexity.py --prune
```

### Content assertions

- `sh -c 'test "$(grep -c "uuid.uuid4" backend/sessions/routes_open.py)" -eq 1'`
- `sh -c '! grep -n "routes_open.py" scripts/complexity_baseline.json scripts/baselines/names.json'`

### Command exit codes

- `uv run --project . ruff check backend/sessions tests/test_create_refusals.py` returns 0
- `uv run --project . ruff format --check backend/sessions tests/test_create_refusals.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 backend/sessions/routes_open.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/sessions/routes_open.py tests/test_create_refusals.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_create_refusals.py tests/test_server_session_create.py tests/test_server_session_create_tools.py tests/test_server_session_isolate.py tests/test_server_session_role.py tests/test_server_session_driver_params.py tests/test_continue_from_494.py tests/test_server_signals.py tests/test_handler_dispatch.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The tests create sessions of each kind through the route over a served backend, and read the manifest, the folder and the answer.

## rules

- 11 and 14: each field that can be refused has its function, and the route reads values that are right.
- 16: a session asked for is a Struct, checked once where the body comes in.
- 18: `_asked_session` writes nothing; the folder, the transcript and the session are written by the route in three places.
- 19: each refusal keeps the error it came from.

## done criteria

`session_create` is under the limit of 10 and holds no check of a field.

## notes

Two ids were minted, one for the folder of a session with no workspace and one for the rest, and the first was used for both where the session had its own folder. One id does for every case.

The answer's settings were read back from the catalog. The settings the session was made with are the settings that are kept, so the manifest at hand holds them.

`_asked_session` catches `ValueError` alone, and the folder is made outside it, so a path with a null byte is the fault it was.

`UnicodeDecodeError` is a `ValueError`.

The route answered 503 for an app without sessions. Card 618 makes the sessions with the app, so the branch goes.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file and its test, with the baselines.
