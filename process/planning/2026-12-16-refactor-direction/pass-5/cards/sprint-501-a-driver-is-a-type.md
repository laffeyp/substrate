---
id: 501
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 501 — a driver is a type

*Committed in substrate-ui.*

## scope

`topologies/session/model_drivers/driver.py` holds the frozen Structs `Driver`, `ModelFamily` and `ModelPin`. `KNOWN_CLI_ADAPTERS` is a `dict[str, Driver]`, and every reader of it, in the session and in the daemon, reads fields. What one driver does differently from another is found in a table by its name, and no module asks for it by a chain of names.

## prerequisites

- 407 (changes the imports of `responders.py`, `ollama_probe.py` and `roster.py`)
- 419 (changes the imports of `test_harness_driver_streams.py`, `test_harness_driver_profiles.py`, `test_driver_slash_pass_through_123.py`, `test_server.py` and `test_server_composition_111.py`)
- 425, 429 (change `daemon/sessions/routes_turn.py`)
- 437–439, 447, 448, 462, 463 (change `scripts/complexity_baseline.json`)
- 453 (the last card that changes `.importlinter` and `tests/orchestration/test_modules_import_alone.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, the row of the driver
- `topologies/session/model_drivers/cli_catalog.py`, `cli_versions.py`, `ollama_probe.py`, `responders.py`, `roster.py`
- `daemon/drivers/login.py`, `daemon/drivers/routes.py`
- `daemon/sessions/routes_turn.py`, `daemon/sessions/routes_agent.py`
- the ten tests under "Files modified"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every driver, model, flag, default and argv is the one of today, in the order of today.
- `/api/models` answers the same JSON, key for key. `default_pin_id` stands in the answer of a live list and in no other.
- Each refusal of the sign-in, the sign-out and the status route keeps its code and its text, a command that is no argv list among them.

## artifact contract

### Files created

- `topologies/session/model_drivers/driver.py`

### Files modified

- `topologies/session/model_drivers/cli_catalog.py`, `cli_versions.py`, each whole
- `topologies/session/model_drivers/ollama_probe.py`, `responders.py`, `roster.py`
- `daemon/drivers/login.py`, `daemon/drivers/routes.py`, `daemon/sessions/routes_turn.py`
- `tests/orchestration/drivers/test_cli_reasoning_argv.py`, `test_harness_driver_profiles.py`, `test_harness_driver_streams.py`, `test_roster_discovery.py`, `test_roster_reasoning_levels.py`
- `tests/test_daemon_descriptor_bound.py`, `tests/test_driver_slash_pass_through_123.py`, `tests/test_pty_routes_characterization.py`, `tests/test_server.py`, `tests/test_server_composition_111.py`
- `.importlinter`, two lines; `tests/orchestration/test_modules_import_alone.py`, one line of its list
- `scripts/complexity_baseline.json`, `scripts/dead_code_baseline.json`, `scripts/baselines/names.json`
- `WORKING_AGREEMENT.md`, two rows and a new one

`daemon/sessions/routes_agent.py` asks the catalog for its names alone, which a `dict[str, Driver]` gives as before. It does not change.

### Edits

Line numbers are those of `c8944615`.

1. **`topologies/session/model_drivers/driver.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A driver: a command-line program that answers as a model, how it is run, and its models."""

from __future__ import annotations

from enum import StrEnum

from msgspec import Struct


class McpStyle(StrEnum):
    CLAUDE_CONFIG = "claude-mcp-config"
    CODEX_CONFIG = "codex-config"
    CURSOR_WORKSPACE_FILE = "cursor-workspace-file"


class ModelPin(Struct, frozen=True):
    id: str
    label: str
    flag: tuple[str, ...]


class ModelFamily(Struct, frozen=True):
    id: str
    label: str
    default_pin: str
    pins: tuple[ModelPin, ...]

    def pin(self, pin_id: str) -> ModelPin | None:
        return next((pin for pin in self.pins if pin.id == pin_id), None)


class Driver(Struct, frozen=True, kw_only=True):
    name: str
    command: tuple[str, ...] = ()
    isolation_flags: tuple[str, ...] = ()
    system_flag: tuple[str, ...] = ()
    env: dict[str, str] = {}
    stream_format: str | None = None
    stream_flags: tuple[str, ...] = ()
    mcp_style: McpStyle | None = None
    slash_commands: bool = False
    login_command: tuple[str, ...] = ()
    logout_command: tuple[str, ...] = ()
    status_command: tuple[str, ...] = ()
    list_command: tuple[str, ...] = ()
    versions: tuple[ModelFamily, ...] = ()
    default_family: str | None = None
    reasoning_levels: tuple[str, ...] = ()
```

2. **`topologies/session/model_drivers/cli_catalog.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The drivers Substrate can speak with, each with its argv, its profile and its models."""

from __future__ import annotations

from topologies.session.model_drivers.driver import Driver, McpStyle, ModelFamily, ModelPin

CLAUDE = Driver(
    name="claude",
    command=("claude", "-p"),
    isolation_flags=(
        "--strict-mcp-config",
        "--setting-sources",
        "",
        "--dangerously-skip-permissions",
    ),
    system_flag=("--system-prompt",),
    env={"CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS": "1"},
    stream_format="claude-stream-json",
    stream_flags=("--output-format", "stream-json", "--verbose"),
    mcp_style=McpStyle.CLAUDE_CONFIG,
    slash_commands=True,
    login_command=("claude", "auth", "login"),
    logout_command=("claude", "auth", "logout"),
    status_command=("claude", "auth", "status"),
    versions=(
        ModelFamily(
            id="opus",
            label="Opus",
            default_pin="opus-5-5",
            pins=(
                ModelPin("opus-5-5", "5.5", ("--model", "claude-opus-5-5")),
                ModelPin("opus-4-8", "4.8", ("--model", "claude-opus-4-8")),
                ModelPin("opus-4-7", "4.7", ("--model", "claude-opus-4-7")),
                ModelPin("opus-4-6", "4.6", ("--model", "claude-opus-4-6")),
                ModelPin("opus-4-5", "4.5", ("--model", "claude-opus-4-5")),
                ModelPin("opus-4-1", "4.1", ("--model", "claude-opus-4-1")),
                ModelPin("opus-4", "4", ("--model", "claude-opus-4")),
                ModelPin("opus-3", "3", ("--model", "claude-3-opus")),
            ),
        ),
        ModelFamily(
            id="sonnet",
            label="Sonnet",
            default_pin="sonnet-5-5",
            pins=(
                ModelPin("sonnet-5-5", "5.5", ("--model", "claude-sonnet-5-5")),
                ModelPin("sonnet-4-6", "4.6", ("--model", "claude-sonnet-4-6")),
                ModelPin("sonnet-4-5", "4.5", ("--model", "claude-sonnet-4-5")),
                ModelPin("sonnet-4", "4", ("--model", "claude-sonnet-4")),
                ModelPin("sonnet-3-7", "3.7", ("--model", "claude-3-7-sonnet")),
                ModelPin("sonnet-3-5", "3.5", ("--model", "claude-3-5-sonnet")),
                ModelPin("sonnet-3", "3", ("--model", "claude-3-sonnet")),
            ),
        ),
        ModelFamily(
            id="haiku",
            label="Haiku",
            default_pin="haiku-4-5",
            pins=(
                ModelPin("haiku-4-5", "4.5", ("--model", "claude-haiku-4-5")),
                ModelPin("haiku-3-5", "3.5", ("--model", "claude-3-5-haiku")),
                ModelPin("haiku-3", "3", ("--model", "claude-3-haiku")),
            ),
        ),
        ModelFamily(
            id="fable",
            label="Fable",
            default_pin="fable-5-1",
            pins=(
                ModelPin("fable-5-1", "5.1", ("--model", "claude-fable-5-1")),
                ModelPin("fable-5", "5", ("--model", "claude-fable-5")),
            ),
        ),
    ),
    default_family="opus",
    reasoning_levels=("low", "medium", "high", "xhigh", "max"),
)

CODEX = Driver(
    name="codex",
    command=(
        "codex",
        "exec",
        "--skip-git-repo-check",
        "--dangerously-bypass-approvals-and-sandbox",
    ),
    stream_format="codex-json",
    stream_flags=("--json",),
    mcp_style=McpStyle.CODEX_CONFIG,
    login_command=("codex", "login", "--device-auth"),
    logout_command=("codex", "logout"),
    status_command=("codex", "login", "status"),
    versions=(
        ModelFamily(
            id="gpt-6",
            label="GPT-6",
            default_pin="gpt-6-astra",
            pins=(
                ModelPin("gpt-6-astra", "Astra", ("-m", "gpt-6-astra")),
                ModelPin("gpt-6-sol", "Sol", ("-m", "gpt-6-sol")),
                ModelPin("gpt-6-luna", "Luna", ("-m", "gpt-6-luna")),
            ),
        ),
        ModelFamily(
            id="gpt-5-6",
            label="GPT-5.6",
            default_pin="gpt-5-6-sol",
            pins=(
                ModelPin("gpt-5-6-sol", "Sol", ("-m", "gpt-5.6-sol")),
                ModelPin("gpt-5-6-terra", "Terra", ("-m", "gpt-5.6-terra")),
                ModelPin("gpt-5-6-luna", "Luna", ("-m", "gpt-5.6-luna")),
            ),
        ),
        ModelFamily(
            id="gpt-5",
            label="GPT-5",
            default_pin="gpt-5-5",
            pins=(
                ModelPin("gpt-5-5", "5.5", ("-m", "gpt-5.5")),
                ModelPin("gpt-5-4", "5.4", ("-m", "gpt-5.4")),
            ),
        ),
    ),
    default_family="gpt-6",
    reasoning_levels=("minimal", "low", "medium", "high", "xhigh"),
)

CURSOR_AGENT = Driver(
    name="cursor-agent",
    command=("cursor-agent", "-p", "--trust", "--force", "--sandbox", "disabled"),
    stream_format="cursor-stream-json",
    stream_flags=("--output-format", "stream-json"),
    mcp_style=McpStyle.CURSOR_WORKSPACE_FILE,
    login_command=("cursor-agent", "login"),
    logout_command=("cursor-agent", "logout"),
    status_command=("cursor-agent", "status"),
    list_command=("cursor-agent", "--list-models"),
    versions=(
        ModelFamily(
            id="sonnet",
            label="Sonnet",
            default_pin="sonnet-4-thinking",
            pins=(
                ModelPin("sonnet-4-thinking", "4 thinking", ("--model", "sonnet-4-thinking")),
                ModelPin("sonnet-4", "4", ("--model", "sonnet-4")),
            ),
        ),
        ModelFamily(
            id="opus",
            label="Opus",
            default_pin="opus-4",
            pins=(ModelPin("opus-4", "4", ("--model", "opus-4")),),
        ),
        ModelFamily(
            id="gpt",
            label="GPT",
            default_pin="gpt-5-5",
            pins=(
                ModelPin("gpt-5-5", "5.5", ("--model", "gpt-5.5")),
                ModelPin("gpt-5", "5", ("--model", "gpt-5")),
            ),
        ),
    ),
    default_family="sonnet",
    reasoning_levels=("low", "medium", "high"),
)

KNOWN_CLI_ADAPTERS: dict[str, Driver] = {
    driver.name: driver for driver in (CLAUDE, CODEX, CURSOR_AGENT)
}
```

3. **`topologies/session/model_drivers/cli_versions.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The models of each driver, as its program lists them or as the catalog does, and the argv that
runs one."""

from __future__ import annotations

import subprocess
import time
from collections import defaultdict
from collections.abc import Callable
from typing import Any

from msgspec import UNSET, Struct, UnsetType

from topologies.session.model_drivers.cli_catalog import KNOWN_CLI_ADAPTERS
from topologies.session.model_drivers.driver import Driver, ModelFamily, ModelPin

_VERSION_CACHE_TTL_S = 300.0
_LIST_TIMEOUT_S = 6.0
_DEFAULT_MARK = "(default)"


class VersionTree(Struct, frozen=True):
    families: tuple[ModelFamily, ...]
    default_family: str | None
    source: str
    default_pin_id: str | None | UnsetType = UNSET

    def pin(self, version: str | None) -> ModelPin | None:
        wanted = self.default_family if version is None else version
        for family in self.families:
            if family.id == wanted:
                return family.pin(family.default_pin)
            if version is not None and (pin := family.pin(version)) is not None:
                return pin
        return None


def _listed_model(line: str) -> str | None:
    words = line.split()
    if not words or not words[0][0].isalpha() or words[0].endswith(":"):
        return None
    if len(words) > 1 and words[1] not in ("-", _DEFAULT_MARK):
        return None
    return words[0]


def parse_cursor_agent_list_models(text: str) -> VersionTree | None:
    listed = [
        (model, line) for line in text.splitlines() if (model := _listed_model(line)) is not None
    ]
    if not listed:
        return None
    families: defaultdict[str, list[ModelPin]] = defaultdict(list)
    for model, _line in listed:
        families[model.split("-")[0]].append(ModelPin(model, model, ("--model", model)))
    return VersionTree(
        families=tuple(
            ModelFamily(family, family.capitalize(), pins[0].id, tuple(pins))
            for family, pins in families.items()
        ),
        default_family=next(iter(families)),
        source="live",
        default_pin_id=next((model for model, line in listed if _DEFAULT_MARK in line), None),
    )


_LIST_PARSERS: dict[str, Callable[[str], VersionTree | None]] = {
    "cursor-agent": parse_cursor_agent_list_models
}


def _listed_tree(driver: Driver) -> VersionTree | None:
    parse = _LIST_PARSERS.get(driver.name)
    if parse is None or not driver.list_command:
        return None
    try:
        listing = subprocess.run(
            driver.list_command, capture_output=True, text=True, timeout=_LIST_TIMEOUT_S
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return parse(listing.stdout) if listing.returncode == 0 else None


def _curated_tree(driver: Driver) -> VersionTree:
    return VersionTree(driver.versions, driver.default_family, "curated")


class CliVersions:
    def __init__(self) -> None:
        self._probed: dict[str, tuple[float, VersionTree]] = {}

    def probe(self, name: str) -> VersionTree:
        now = time.monotonic()
        if name in self._probed:
            probed_at, known = self._probed[name]
            if now - probed_at < _VERSION_CACHE_TTL_S:
                return known
        driver = KNOWN_CLI_ADAPTERS.get(name, Driver(name=name))
        tree = _listed_tree(driver) or _curated_tree(driver)
        self._probed[name] = (now, tree)
        return tree

    def command(self, name: str, version: str | None = None) -> list[str] | None:
        driver = KNOWN_CLI_ADAPTERS.get(name)
        if driver is None:
            return None
        pin = self.probe(name).pin(version)
        return [*driver.command, *driver.isolation_flags, *(pin.flag if pin is not None else ())]


def cache_layout_refusal(driver_name: str, settings: dict[str, Any] | None) -> str | None:
    if not settings or not settings.get("cache_layout"):
        return None
    driver = KNOWN_CLI_ADAPTERS.get(driver_name)
    if driver is not None and driver.system_flag:
        return None
    return (
        "driver_params.cache_layout needs a driver with a system channel flag; "
        f"{driver_name!r} has none"
    )


def _claude_effort(command: list[str], level: str) -> list[str]:
    return [*command, "--effort", level]


def _codex_effort(command: list[str], level: str) -> list[str]:
    return [*command, "-c", f"model_reasoning_effort={level}"]


def _cursor_agent_effort(command: list[str], level: str) -> list[str]:
    if "--model" not in command[:-1]:
        return command
    place = command.index("--model") + 1
    return [*command[:place], f"{command[place]}[effort={level}]", *command[place + 1 :]]


_EFFORT_ARGV: dict[str, Callable[[list[str], str], list[str]]] = {
    "claude": _claude_effort,
    "codex": _codex_effort,
    "cursor-agent": _cursor_agent_effort,
}


def effort_argv(name: str, level: str, command: list[str]) -> list[str]:
    with_effort = _EFFORT_ARGV.get(name)
    if level == "off" or with_effort is None:
        return command
    return with_effort(command, level)
```

4. **`topologies/session/model_drivers/ollama_probe.py`**, line 96. Old:

```python
            levels = KNOWN_CLI_ADAPTERS[name].get("reasoning_levels") or []
```

New:

```python
            levels = KNOWN_CLI_ADAPTERS[name].reasoning_levels
```

5. **`topologies/session/model_drivers/responders.py`**, line 19. Old:

```python
from topologies.session.model_drivers.cli_versions import CliVersions
```

New:

```python
from topologies.session.model_drivers.driver import McpStyle
from topologies.session.model_drivers.cli_versions import CliVersions
```

Lines 60–92, from `def _owned_workspace` to the end of `write_mcp_config`. New:

```python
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
```

Above `class Responders:`. New:

```python
def _claude_url_flags(url: str) -> list[str]:
    server = {"mcpServers": {SUBSTRATE_MCP_SERVER: {"type": "http", "url": url}}}
    return ["--mcp-config", json.dumps(server)]


def _codex_url_flags(url: str) -> list[str]:
    return ["-c", f"mcp_servers.{SUBSTRATE_MCP_SERVER}.url={json.dumps(url)}"]


_URL_FLAGS: dict[McpStyle, Callable[[str], list[str]]] = {
    McpStyle.CLAUDE_CONFIG: _claude_url_flags,
    McpStyle.CODEX_CONFIG: _codex_url_flags,
}


```

Lines 124–133. Old:

```python
            profile = KNOWN_CLI_ADAPTERS[name]
            responder: Any = CommandLineResponder(
                cli_cmd + mcp_argv,
                name=display_name,
                cwd=cli_workspace,
                system_flag=profile.get("system_flag"),
                env=profile.get("env"),
                stream_format=profile.get("stream_format"),
                stream_flags=profile.get("stream_flags"),
            )
```

New:

```python
            driver = KNOWN_CLI_ADAPTERS[name]
            responder: Any = CommandLineResponder(
                cli_cmd + mcp_argv,
                name=display_name,
                cwd=cli_workspace,
                system_flag=list(driver.system_flag) or None,
                env=driver.env,
                stream_format=driver.stream_format,
                stream_flags=list(driver.stream_flags),
            )
```

6. **`topologies/session/model_drivers/roster.py`**, lines 40–50. Old:

```python
    cli = sorted(
        name
        for name, entry in KNOWN_CLI_ADAPTERS.items()
        if (allowed is None or name in allowed)
        and (cmd := entry.get("command"))
        and isinstance(cmd, list)
        and shutil.which(cmd[0])
    )
    cli_login_supported = sorted(
        name for name in cli if KNOWN_CLI_ADAPTERS[name].get("login_command")
    )
```

New:

```python
    cli = sorted(
        name
        for name, driver in KNOWN_CLI_ADAPTERS.items()
        if (allowed is None or name in allowed)
        and driver.command
        and shutil.which(driver.command[0])
    )
    cli_login_supported = sorted(name for name in cli if KNOWN_CLI_ADAPTERS[name].login_command)
```

Lines 61–65. Old:

```python
    version_trees: dict[str, dict[str, Any]] = {}
    for name in cli:
        tree = versions.probe(name)
        if tree.get("families"):
            version_trees[name] = tree
```

New:

```python
    probed = {name: versions.probe(name) for name in cli}
    version_trees = {name: tree for name, tree in probed.items() if tree.families}
```

Line 8, whose name has no use left, goes:

```python
from typing import Any
```

7. **`daemon/drivers/login.py`**, lines 7–12. Old:

```python
import os
import signal
import subprocess
import threading
import uuid
from typing import TYPE_CHECKING, Any
```

New:

```python
import os
import signal
import subprocess
import threading
import uuid
from collections.abc import Callable
from typing import TYPE_CHECKING, Any
```

Lines 23–54. Old: from `_CLI_PTY_MAX_BUFFER` to the end of `cli_status`. New:

```python
_CLI_PTY_MAX_BUFFER = 512 * 1024


def _claude_is_signed_in(printed: str, _said: str) -> bool:
    try:
        return bool(msgspec.json.decode(printed.encode()).get("loggedIn"))
    except msgspec.DecodeError:
        return False


def _is_not_signed_out(_printed: str, said: str) -> bool:
    return "Not logged in" not in said


_IS_SIGNED_IN: dict[str, Callable[[str, str], bool]] = {
    "claude": _claude_is_signed_in,
    "codex": _is_not_signed_out,
    "cursor-agent": _is_not_signed_out,
}

_LOGIN_ENVIRONMENT: dict[str, dict[str, str]] = {"cursor-agent": {"NO_OPEN_BROWSER": "1"}}


def cli_status(cli_name: str, timeout: float = 5.0) -> dict[str, Any]:
    driver = KNOWN_CLI_ADAPTERS.get(cli_name)
    if driver is None:
        return {"authed": None, "raw": "", "detail": "unknown cli"}
    if not driver.status_command:
        return {"authed": None, "raw": "", "detail": "no status_command"}
    if not isinstance(driver.status_command, tuple):
        raise TypeError(f"cli {cli_name!r}: status_command must be an argv list")
    try:
        proc = subprocess.run(
            driver.status_command, capture_output=True, text=True, timeout=timeout
        )
    except subprocess.TimeoutExpired:
        return {"authed": False, "raw": "", "detail": "status probe timed out"}
    except FileNotFoundError:
        return {"authed": False, "raw": "", "detail": "cli binary not found"}
    combined = (proc.stdout + proc.stderr).strip()
    is_signed_in = _IS_SIGNED_IN.get(cli_name)
    if is_signed_in is None:
        return {"authed": None, "raw": combined, "detail": "no parser"}
    return {"authed": is_signed_in(proc.stdout, combined), "raw": combined}
```

Lines 61–68. Old:

```python
    entry = KNOWN_CLI_ADAPTERS.get(cli_name)
    if entry is None:
        raise ValueError(f"unknown cli {cli_name!r}")
    login_cmd = entry.get("login_command")
    if not login_cmd:
        raise ValueError(f"cli {cli_name!r} has no login_command")
    if not isinstance(login_cmd, list):
        raise TypeError(f"cli {cli_name!r}: login_command must be an argv list")
```

New:

```python
    driver = KNOWN_CLI_ADAPTERS.get(cli_name)
    if driver is None:
        raise ValueError(f"unknown cli {cli_name!r}")
    if not driver.login_command:
        raise ValueError(f"cli {cli_name!r} has no login_command")
    if not isinstance(driver.login_command, tuple):
        raise TypeError(f"cli {cli_name!r}: login_command must be an argv list")
```

Lines 74–79. Old:

```python
    env = dict(os.environ)
    if cli_name == "cursor-agent":
        env["NO_OPEN_BROWSER"] = "1"

    proc = subprocess.Popen(  # noqa: S603 — operator-chosen CLI in the catalog
        login_cmd,
```

New:

```python
    env = {**os.environ, **_LOGIN_ENVIRONMENT.get(cli_name, {})}

    proc = subprocess.Popen(  # noqa: S603 — operator-chosen CLI in the catalog
        driver.login_command,
```

8. **`daemon/drivers/routes.py`**, lines 3–8. The note goes (comment 22). Old:

```python
"""The driver routes: CLI sign-in in a pty, sign-out, a CLI's sign-in status, and the model
roster."""


# NOTE: what is a "driver" What is the concept of a driver here and why there are only two files in
# here? What could they be driving?

```

New:

```python
"""The driver routes: CLI sign-in in a pty, sign-out, a CLI's sign-in status, and the model
roster."""

```

Lines 93–105. Old:

```python
    entry = KNOWN_CLI_ADAPTERS.get(cli_name)
    if entry is None:
        h.error(404, f"unknown cli {cli_name!r}")
        return
    logout_cmd = entry.get("logout_command")
    if not logout_cmd:
        h.error(400, f"cli {cli_name!r} has no logout_command")
        return
    if not isinstance(logout_cmd, list):
        h.error(500, f"cli {cli_name!r}: logout_command must be an argv list")
        return
    try:
        proc = subprocess.run(logout_cmd, capture_output=True, text=True, timeout=15)  # noqa: S603
```

New:

```python
    driver = KNOWN_CLI_ADAPTERS.get(cli_name)
    if driver is None:
        h.error(404, f"unknown cli {cli_name!r}")
        return
    if not driver.logout_command:
        h.error(400, f"cli {cli_name!r} has no logout_command")
        return
    if not isinstance(driver.logout_command, tuple):
        h.error(500, f"cli {cli_name!r}: logout_command must be an argv list")
        return
    try:
        proc = subprocess.run(driver.logout_command, capture_output=True, text=True, timeout=15)
```

9. **`daemon/sessions/routes_turn.py`**, lines 102–103. Old:

```python
        driver_name = cast(SessionManifest, h.app.sessions.catalog.get(session_id)).driver
        if not (KNOWN_CLI_ADAPTERS.get(driver_name) or {}).get("slash_commands"):
```

New:

```python
        driver_name = cast(SessionManifest, h.app.sessions.catalog.get(session_id)).driver
        driver = KNOWN_CLI_ADAPTERS.get(driver_name)
        if driver is None or not driver.slash_commands:
```

10. The tests. **`tests/orchestration/drivers/test_cli_reasoning_argv.py`**. Old:

```python
    monkeypatch.setenv("FAKE_FMT", cli_catalog.KNOWN_CLI_ADAPTERS[name]["stream_format"])
```

New:

```python
    monkeypatch.setenv("FAKE_FMT", str(cli_catalog.KNOWN_CLI_ADAPTERS[name].stream_format))
```

**`tests/orchestration/drivers/test_harness_driver_profiles.py`**, in `test_the_claude_profile_switches_off_its_own_setup`. Old:

```python
    entry = cli_catalog.KNOWN_CLI_ADAPTERS["claude"]
    flags = entry["isolation_flags"]
    assert flags == [
        "--strict-mcp-config",
        "--setting-sources",
        "",
        "--dangerously-skip-permissions",
    ]
    assert "--tools" not in flags
    assert entry["system_flag"] == ["--system-prompt"]
    assert entry["env"] == {"CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS": "1"}
```

New:

```python
    driver = cli_catalog.KNOWN_CLI_ADAPTERS["claude"]
    flags = driver.isolation_flags
    assert flags == (
        "--strict-mcp-config",
        "--setting-sources",
        "",
        "--dangerously-skip-permissions",
    )
    assert "--tools" not in flags
    assert driver.system_flag == ("--system-prompt",)
    assert driver.env == {"CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS": "1"}
```

In `test_the_cursor_model_list_heading_is_not_a_model`. Old:

```python
    pins = [p["id"] for fam in parsed["families"] for p in fam["pins"]]
    assert pins == ["auto", "gpt-5.3-codex-low", "composer-2.5"]
    assert parsed["default_pin_id"] == "auto"
    assert parsed["default_family"] == "auto"
```

New:

```python
    pins = [pin.id for family in parsed.families for pin in family.pins]
    assert pins == ["auto", "gpt-5.3-codex-low", "composer-2.5"]
    assert parsed.default_pin_id == "auto"
    assert parsed.default_family == "auto"
```

**`tests/orchestration/drivers/test_harness_driver_streams.py`**. Old:

```python
        "claude": ("claude-stream-json", ["--output-format", "stream-json", "--verbose"]),
        "codex": ("codex-json", ["--json"]),
        "cursor-agent": ("cursor-stream-json", ["--output-format", "stream-json"]),
    }
    for name, (fmt, flags) in expected.items():
        profile = cli_catalog.KNOWN_CLI_ADAPTERS[name]
        assert (profile["stream_format"], profile["stream_flags"]) == (fmt, flags)
```

New:

```python
        "claude": ("claude-stream-json", ("--output-format", "stream-json", "--verbose")),
        "codex": ("codex-json", ("--json",)),
        "cursor-agent": ("cursor-stream-json", ("--output-format", "stream-json")),
    }
    for name, (stream_format, flags) in expected.items():
        driver = cli_catalog.KNOWN_CLI_ADAPTERS[name]
        assert (driver.stream_format, driver.stream_flags) == (stream_format, flags)
```

**`tests/orchestration/drivers/test_roster_discovery.py`**. Old:

```python
from topologies.session.model_drivers.cli_versions import CliVersions
```

New:

```python
from topologies.session.model_drivers.cli_versions import CliVersions, VersionTree
```

Old:

```python
    monkeypatch.setattr(versions, "probe", lambda name: {})
```

New:

```python
    monkeypatch.setattr(versions, "probe", lambda name: VersionTree((), None, "curated"))
```

Old:

```python
        n for n, e in cli_catalog.KNOWN_CLI_ADAPTERS.items() if e.get("command")
```

New:

```python
        name for name, driver in cli_catalog.KNOWN_CLI_ADAPTERS.items() if driver.command
```

**`tests/orchestration/drivers/test_roster_reasoning_levels.py`**, the same two lines. Old:

```python
from topologies.session.model_drivers.cli_versions import CliVersions
```

New:

```python
from topologies.session.model_drivers.cli_versions import CliVersions, VersionTree
```

Old:

```python
    monkeypatch.setattr(versions, "probe", lambda name: {})
```

New:

```python
    monkeypatch.setattr(versions, "probe", lambda name: VersionTree((), None, "curated"))
```

**`tests/test_daemon_descriptor_bound.py`**. Old:

```python
from topologies.session.model_drivers import cli_catalog
from daemon.drivers import login
```

New:

```python
from topologies.session.model_drivers import cli_catalog
from topologies.session.model_drivers.driver import Driver
from daemon.drivers import login
```

Old:

```python
    monkeypatch.setitem(
        cli_catalog.KNOWN_CLI_ADAPTERS, "descriptor-login", {"login_command": ["descriptor-login"]}
    )
```

New:

```python
    monkeypatch.setitem(
        cli_catalog.KNOWN_CLI_ADAPTERS,
        "descriptor-login",
        Driver(name="descriptor-login", login_command=("descriptor-login",)),
    )
```

**`tests/test_driver_slash_pass_through_123.py`**. Old:

```python
import pytest
from _serving import call, serving
```

New:

```python
import msgspec
import pytest
from _serving import call, serving
```

Old:

```python
    monkeypatch.setitem(cli_catalog.KNOWN_CLI_ADAPTERS["claude"], "slash_commands", True)
```

New:

```python
    claude = msgspec.structs.replace(cli_catalog.KNOWN_CLI_ADAPTERS["claude"], slash_commands=True)
    monkeypatch.setitem(cli_catalog.KNOWN_CLI_ADAPTERS, "claude", claude)
```

**`tests/test_pty_routes_characterization.py`**. Old:

```python
from topologies.session.model_drivers import cli_catalog
from daemon.drivers import login
```

New:

```python
from topologies.session.model_drivers import cli_catalog
from topologies.session.model_drivers.driver import Driver
from daemon.drivers import login
```

Old:

```python
        monkeypatch.setitem(cli_catalog.KNOWN_CLI_ADAPTERS, name, {"login_command": [name]})
```

New:

```python
        driver = Driver(name=name, login_command=(name,))
        monkeypatch.setitem(cli_catalog.KNOWN_CLI_ADAPTERS, name, driver)
```

Old:

```python
    monkeypatch.setitem(cli_catalog.KNOWN_CLI_ADAPTERS, "no-login", {"command": ["no-login"]})
    monkeypatch.setitem(
        cli_catalog.KNOWN_CLI_ADAPTERS, "no-binary", {"login_command": ["fake-login-not-on-path"]}
    )
    monkeypatch.setitem(
        cli_catalog.KNOWN_CLI_ADAPTERS, "shell-string", {"login_command": "claude auth login"}
    )
```

New:

```python
    for driver in (
        Driver(name="no-login", command=("no-login",)),
        Driver(name="no-binary", login_command=("fake-login-not-on-path",)),
        Driver(name="shell-string", login_command="claude auth login"),  # type: ignore[arg-type]
    ):
        monkeypatch.setitem(cli_catalog.KNOWN_CLI_ADAPTERS, driver.name, driver)
```

**`tests/test_server_composition_111.py`**. Old:

```python
    families = {f["id"]: f for f in cli_catalog.KNOWN_CLI_ADAPTERS["claude"]["versions"]}
    for family, model in (("opus", "claude-opus-5-5"), ("sonnet", "claude-sonnet-5-5")):
        pin = families[family]["default_pin"]
        flags = {p["id"]: p["flag"] for p in families[family]["pins"]}
        assert flags[pin] == ["--model", model]
```

New:

```python
    families = {family.id: family for family in cli_catalog.KNOWN_CLI_ADAPTERS["claude"].versions}
    for family, model in (("opus", "claude-opus-5-5"), ("sonnet", "claude-sonnet-5-5")):
        pin = families[family].pin(families[family].default_pin)
        assert pin is not None and pin.flag == ("--model", model)
```

**`tests/test_server.py`**. Old:

```python
from topologies.session.session_management import state_folders  # noqa: E402
```

New:

```python
from topologies.session.model_drivers.cli_versions import VersionTree  # noqa: E402
from topologies.session.model_drivers.driver import ModelFamily, ModelPin  # noqa: E402
from topologies.session.session_management import state_folders  # noqa: E402
```

Old:

```python
    monkeypatch.setattr(
        app.cli_versions,
        "probe",
        lambda name: {
            "families": [{"family": "auto", "models": ["auto"]}],
            "source": "curated",
        },
    )
```

New:

```python
    auto = ModelFamily("auto", "Auto", "auto", (ModelPin("auto", "auto", ("--model", "auto")),))
    monkeypatch.setattr(
        app.cli_versions, "probe", lambda name: VersionTree((auto,), "auto", "curated")
    )
```

11. **`.importlinter`**, in `session-layers`. Old:

```ini
	model_drivers.cli_catalog : model_drivers.cli_versions : model_drivers.context_window : model_drivers.model_class :
```

New:

```ini
	model_drivers.cli_catalog : model_drivers.cli_versions : model_drivers.context_window : model_drivers.driver : model_drivers.model_class :
```

In `members-topologies-session-model_drivers`. Old:

```ini
	cli_catalog : cli_versions : context_window : mcp_channel :
```

New:

```ini
	cli_catalog : cli_versions : context_window : driver : mcp_channel :
```

**`tests/orchestration/test_modules_import_alone.py`**. Old:

```python
        "topologies.session.model_drivers.context_window",
```

New:

```python
        "topologies.session.model_drivers.context_window",
        "topologies.session.model_drivers.driver",
```

12. The baselines. **`scripts/baselines/names.json`**: the form names the field `env`. Old:

```json
  "substrate-ui/topologies/session/model_drivers/cli_versions.py": 4,
  "substrate-ui/topologies/session/model_drivers/context_window.py": 1,
```

New:

```json
  "substrate-ui/topologies/session/model_drivers/context_window.py": 1,
  "substrate-ui/topologies/session/model_drivers/driver.py": 1,
```

**`scripts/dead_code_baseline.json`**, above the entry of `topologies/session/model_drivers/context_window.py`. One field is written for the window alone:

```json
    {
      "file": "topologies/session/model_drivers/cli_versions.py",
      "kind": "unused variable",
      "symbol": "default_pin_id",
      "note": "a field of the JSON answer of /api/models"
    },
```

Then, for the functions that are simpler now:

```
uv run --project . python scripts/check_complexity.py --prune
```

13. **`WORKING_AGREEMENT.md`**, above the row of the CLI-adapter catalog, a new one:

```
| A driver: a command-line program that answers as a model, with its argv, its profile, its sign-in commands and its models | `topologies/session/model_drivers/driver.py` | `Driver`, frozen, with its `name`; `ModelFamily` and `ModelPin`, which its `versions` hold; `McpStyle`, the three ways a program is told of an MCP server. Writes no state. |
```

The row of the catalog. Old:

```
Interface: `KNOWN_CLI_ADAPTERS`. The daemon's sign-in terminals
```

New:

```
Interface: `KNOWN_CLI_ADAPTERS`, each `Driver` by its name. The daemon's sign-in terminals
```

The row of the versions. Old:

```
Interface: `CliVersions` (`probe`, `command`), `cache_layout_refusal`,
```

New:

```
Interface: `CliVersions` (`probe`, which gives a `VersionTree`, and `command`), `cache_layout_refusal`,
```

### Content assertions

- `sh -c '! git grep -nE "(==|in) \(?\"(claude|codex|cursor-agent)\"" -- topologies/session/model_drivers/cli_versions.py topologies/session/model_drivers/responders.py topologies/session/model_drivers/roster.py daemon'`
- `sh -c '! grep -n "NOTE" daemon/drivers/routes.py'`
- Each driver is under its own name, and holds what the dict of the last commit held. This runs before the commit:

```
git show HEAD:topologies/session/model_drivers/cli_catalog.py > "$TMPDIR/cli_catalog_before.py"
uv run --project . python - "$TMPDIR/cli_catalog_before.py" <<'PY'
import runpy
import sys

import msgspec

from topologies.session.model_drivers.cli_catalog import KNOWN_CLI_ADAPTERS

before = runpy.run_path(sys.argv[1])["KNOWN_CLI_ADAPTERS"]
now = msgspec.to_builtins(KNOWN_CLI_ADAPTERS)
assert list(before) == list(now)
for name, entry in before.items():
    driver = msgspec.json.decode(msgspec.json.encode(now[name]))
    assert driver.pop("name") == name
    assert len(driver) == 15
    assert {key: value for key, value in driver.items() if key in entry} == entry, name
    assert not any(value for key, value in driver.items() if key not in entry), name
PY
```

### Command exit codes

- `uv run --project . ruff check daemon topologies tests` returns 0
- `uv run --project . ruff format --check daemon topologies tests` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904 topologies/session/model_drivers/driver.py topologies/session/model_drivers/cli_catalog.py topologies/session/model_drivers/cli_versions.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/model_drivers/driver.py topologies/session/model_drivers/cli_catalog.py topologies/session/model_drivers/cli_versions.py topologies/session/model_drivers/responders.py topologies/session/model_drivers/roster.py daemon/drivers/login.py daemon/drivers/routes.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/drivers tests/orchestration/test_modules_import_alone.py tests/test_pty_routes_characterization.py tests/test_daemon_descriptor_bound.py tests/test_driver_slash_pass_through_123.py tests/test_server.py tests/test_server_composition_111.py tests/test_handler_dispatch.py tests/test_server_agent_compat.py tests/test_server_session_driver_params.py tests/test_server_security_boundary_110.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_pty_routes_characterization.py` signs in through the four routes of a served daemon and pins each answer. `test_cli_reasoning_argv.py` starts a stand-in program and reads the argv it got.

## rules

- 12: `defaultdict` groups the models; `msgspec.structs.replace` makes a changed copy.
- 13: what differs from driver to driver is Strategy, a table of functions: the flags of an MCP address, the argv of a level, the parser of a list, the question whether one is signed in.
- 16: a driver has fields and a type. The three styles are an `Enum`.
- 18: `VersionTree.pin` takes a version and gives a pin, and runs no program.

## done criteria

A driver is a `Driver` everywhere, and adding one is a value in the catalog and a line in the tables it needs.

## notes

More than two files change because a dict and a `Driver` cannot stand under one name: each reader changes with the catalog.

The three checks that a command is an argv list stay, against a tuple. The type makes them needless for the catalog, and `test_start_refuses_a_cli_it_cannot_spawn` pins the answer 500 of one.

`mcp_flags` raised `ValueError` for a style it did not know. A style is a member of `McpStyle` now, and the type checker refuses any other.

A list that only the parser of another driver could read was asked for and thrown away. `cursor-agent` alone has a `list_command`, and it has its parser.

`system_flag=list(...) or None` keeps what the Responder reads from it: no flag, no system channel.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One type and every reader of it, one concept.
