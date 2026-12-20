---
id: 504
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 504 — each kind of Responder is built in one place

*Committed in substrate-ui.*

## scope

In `model_drivers/responders.py` `Responders.responder` picks the kind of Responder a name asks for, and one method builds each: a driver's and an Ollama model's. The answer is typed `Responder`.

## prerequisites

- 407, 501 (leave the module this card replaces)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/model_drivers/responders.py`, as card 501 leaves it
- `topologies/session/model_drivers/cli_versions.py`, `driver.py`, as card 501 leaves them
- `../substrate/src/substrate_language_models/model_call.py`, `Responder`
- `topologies/session/session_management/session_creation/from_manifest.py`, the calls
- `tests/orchestration/drivers/test_driver_effort_and_cache.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same name, settings, workspace and session give the same Responder, and any difference gives another. A `deterministic` one is made anew each time. A script is no part of the key.
- The argv, the name, the folder and each default are those of today.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/model_drivers/responders.py`
- `scripts/baselines/names.json`, one number

### Edits

**`topologies/session/model_drivers/responders.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Responder a session speaks to, built from a name and a person's settings, and how a driver's
program is told of the session's tools."""

from __future__ import annotations

import json
from collections.abc import Callable
from enum import StrEnum
from pathlib import Path
from typing import Any

from substrate_language_models.command_line.responder import CommandLineResponder
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import Responder
from substrate_language_models.ollama.responder import OllamaResponder

from topologies.session.model_drivers.cli_catalog import KNOWN_CLI_ADAPTERS
from topologies.session.model_drivers.cli_versions import CliVersions, effort_argv
from topologies.session.model_drivers.context_window import DriverContextCache
from topologies.session.model_drivers.driver import Driver, McpStyle
from topologies.session.model_drivers.ollama_probe import OllamaProbe
from topologies.session.session_vocabulary.kinds import SUBSTRATE_MCP_SERVER

_CONTEXT_TOKENS_NOT_REPORTED = 32768
_MOST_CONTEXT_TOKENS = 262144


class DriverParamKey(StrEnum):
    THINK = "think"
    MAX_TOKENS = "max_tokens"
    CONTEXT_LENGTH = "num_ctx"
    TIMEOUT = "timeout"
    DRIVER_VERSION = "driver_version"
    CACHE_LAYOUT = "cache_layout"
    SCRIPT = "script"
    REASONING_EFFORT = "reasoning_effort"


type SettingsKey = tuple[tuple[str, Any], ...]


def _settings_key(settings: dict[str, Any]) -> SettingsKey:
    return tuple(
        sorted((key, value) for key, value in settings.items() if key != DriverParamKey.SCRIPT)
    )


def _claude_url_flags(url: str) -> list[str]:
    server = {"mcpServers": {SUBSTRATE_MCP_SERVER: {"type": "http", "url": url}}}
    return ["--mcp-config", json.dumps(server)]


def _codex_url_flags(url: str) -> list[str]:
    return ["-c", f"mcp_servers.{SUBSTRATE_MCP_SERVER}.url={json.dumps(url)}"]


_URL_FLAGS: dict[McpStyle, Callable[[str], list[str]]] = {
    McpStyle.CLAUDE_CONFIG: _claude_url_flags,
    McpStyle.CODEX_CONFIG: _codex_url_flags,
}


def _context_tokens_to_ask_for(model: str) -> int:
    try:
        reported = OllamaResponder(model=model).context_tokens()
    except Exception:  # noqa: BLE001 — Ollama does not say: the session opens with the default
        reported = _CONTEXT_TOKENS_NOT_REPORTED
    return min(reported, _MOST_CONTEXT_TOKENS)


class Responders:
    def __init__(
        self, versions: CliVersions, probe: OllamaProbe, sessions_folder: Callable[[], Path]
    ) -> None:
        self._versions = versions
        self._probe = probe
        self._sessions_folder = sessions_folder
        self._built: dict[tuple[str, SettingsKey, str | None, str | None], Responder] = {}
        self.mcp_base: str | None = None
        self.context_cache = DriverContextCache()

    def set_mcp_address(self, base: str | None) -> None:
        self.mcp_base = base

    def _mcp_url(self, session_id: str) -> str:
        return f"{self.mcp_base}/api/session/{session_id}/mcp"

    def _owned_workspace(self, workspace: str | None) -> bool:
        if not workspace:
            return False
        try:
            return Path(workspace).resolve().is_relative_to(self._sessions_folder().resolve())
        except OSError:
            return False

    def mcp_flags(
        self, name: str, session_id: str | None, workspace: str | None = None
    ) -> list[str]:
        driver = KNOWN_CLI_ADAPTERS.get(name)
        if driver is None or driver.mcp_style is None or not session_id or not self.mcp_base:
            return []
        if driver.mcp_style is McpStyle.CURSOR_WORKSPACE_FILE:
            return ["--approve-mcps"] if self._owned_workspace(workspace) else []
        return _URL_FLAGS[driver.mcp_style](self._mcp_url(session_id))

    def write_mcp_config(self, name: str, session_id: str, workspace: str) -> None:
        driver = KNOWN_CLI_ADAPTERS.get(name)
        if driver is None or driver.mcp_style is not McpStyle.CURSOR_WORKSPACE_FILE:
            return
        if not self.mcp_base or not self._owned_workspace(workspace):
            return
        config = Path(workspace) / ".cursor" / "mcp.json"
        config.parent.mkdir(parents=True, exist_ok=True)
        servers = {"mcpServers": {SUBSTRATE_MCP_SERVER: {"url": self._mcp_url(session_id)}}}
        config.write_text(json.dumps(servers), encoding="utf-8")

    def responder(
        self,
        name: str,
        params: dict[str, Any] | None = None,
        *,
        workspace: str | None = None,
        session_id: str | None = None,
    ) -> Responder:
        if name == "deterministic":
            return DeterministicResponder(seed=0)
        settings = params or {}
        driver = KNOWN_CLI_ADAPTERS.get(name)
        folder = workspace if driver is not None else None
        mcp_flags = self.mcp_flags(name, session_id, folder)
        key = (name, _settings_key(settings), folder, session_id if mcp_flags else None)
        if key not in self._built:
            self._built[key] = (
                self._ollama_responder(name, settings)
                if driver is None
                else self._driver_responder(driver, settings, folder, mcp_flags)
            )
        return self._built[key]

    def _driver_responder(
        self, driver: Driver, settings: dict[str, Any], folder: str | None, mcp_flags: list[str]
    ) -> Responder:
        asked = settings.get(DriverParamKey.DRIVER_VERSION)
        version = asked if isinstance(asked, str) and asked else None
        command = self._versions.command(driver.name, version=version)
        if command is None:
            raise ValueError(f"no command for CLI driver {driver.name!r}")
        effort = settings.get(DriverParamKey.REASONING_EFFORT)
        if isinstance(effort, str):
            command = effort_argv(driver.name, effort, command)
        return CommandLineResponder(
            [*command, *mcp_flags],
            name=f"{driver.name}:{version}" if version else driver.name,
            cwd=folder,
            system_flag=list(driver.system_flag) or None,
            env=driver.env,
            stream_format=driver.stream_format,
            stream_flags=list(driver.stream_flags),
        )

    def _ollama_responder(self, model: str, settings: dict[str, Any]) -> Responder:
        context_tokens = _context_tokens_to_ask_for(model)
        thinks = self._probe.supports_thinking(model)
        timeout = settings.get(DriverParamKey.TIMEOUT)
        return OllamaResponder(
            model=model,
            think=bool(settings.get(DriverParamKey.THINK, thinks)),
            max_tokens=int(settings.get(DriverParamKey.MAX_TOKENS, 0)),
            num_ctx=int(settings.get(DriverParamKey.CONTEXT_LENGTH, context_tokens)),
            timeout=float(timeout) if timeout is not None else None,
            reasoning_effort=settings.get(DriverParamKey.REASONING_EFFORT),
        )
```

**`scripts/baselines/names.json`**. `params` is the one abbreviation left, and its callers pass it by name. Old:

```json
  "substrate-ui/topologies/session/model_drivers/responders.py": 6,
```

New:

```json
  "substrate-ui/topologies/session/model_drivers/responders.py": 1,
```

### Content assertions

- `sh -c '! grep -nE "\-> Any|: Any = " topologies/session/model_drivers/responders.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/model_drivers/responders.py` returns 0
- `uv run --project . ruff format --check topologies/session/model_drivers/responders.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904 topologies/session/model_drivers/responders.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/model_drivers/responders.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/drivers tests/orchestration/session/test_session_owners.py tests/test_server_session_driver_params.py tests/test_harness_drivers_129.py tests/test_cli_driver_workspace_114.py tests/test_app_cli_folder_115.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_cli_driver_workspace_114.py` runs a stand-in program in a session's workspace, and `test_driver_effort_and_cache.py` asks for one Responder twice.

## rules

- 14: `responder` picks and keeps, and two methods build.
- 16: each key of the settings is read by its `DriverParamKey`, and the answer has a type.

## done criteria

A Responder is built in the method of its kind, and nothing in the module answers `Any`.

## notes

The old body looked in its store before it asked for `deterministic`, which it never kept there.

An Ollama model is still asked whether it thinks before the person's own setting is read, as today, so the probe holds its answer either way.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
