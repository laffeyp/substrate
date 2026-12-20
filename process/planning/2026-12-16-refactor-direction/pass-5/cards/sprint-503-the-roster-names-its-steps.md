---
id: 503
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 503 — the roster names its steps, and reasoning has a type

*Committed in substrate-ui.*

## scope

`ollama_probe.py` gives a model's reasoning levels as `ReasoningLevels`, a frozen Struct, and reads Ollama's answer with no `Any`. `roster.py`, which lists them for each model, is cut into one function for each question it asks, and imports at its top.

## prerequisites

- 407 (changes the imports of both modules)
- 501, 502 (change both modules, and `test_roster_reasoning_levels.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/model_drivers/ollama_probe.py`, as card 502 leaves it
- `topologies/session/model_drivers/roster.py`, as card 501 leaves it
- `daemon/drivers/routes.py`, `models_endpoint`
- `tests/orchestration/drivers/test_roster_reasoning_levels.py`, `test_roster_discovery.py`, `test_ollama_probe_one_request.py`
- `tests/test_server.py`, `test_models_endpoint_lists_drivers_with_a_default`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `/api/models` answers the same JSON, key for key and in the same order.
- An Ollama that does not answer leaves the drivers and `deterministic` in the roster, and the probe caches nothing.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/model_drivers/ollama_probe.py`
- `topologies/session/model_drivers/roster.py`
- `tests/orchestration/drivers/test_roster_reasoning_levels.py`, `test_ollama_probe_one_request.py`
- `scripts/dead_code_baseline.json`, one entry; `scripts/baselines/names.json`, one line
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`topologies/session/model_drivers/ollama_probe.py`**, lines 12–13, as card 407 leaves them. Old:

```python
import msgspec
from substrate_language_models.ollama.connection import ollama_base_url
```

New:

```python
import msgspec
from msgspec import Struct
from substrate_language_models.ollama.connection import ollama_base_url
```

Lines 19–43, from `@dataclass` to the end of `thinking_to_levels`. Old:

```python
@dataclass(frozen=True)
class OllamaAnswer:
    parameter_size: object
    thinks: bool
    reasoning: dict[str, Any]


def thinking_to_levels(thinking: Any) -> dict[str, Any]:
    values = thinking.get("values") if isinstance(thinking, dict) else None
    if not isinstance(values, list):
        return {"levels": [], "default": None, "can_disable": False}
    levels: list[str] = []
    can_disable = False
    for v in values:
        if v is False:
            can_disable = True
        elif v is True:
            levels.append("on")
        elif isinstance(v, str):
            levels.append(v)
    raw_default = thinking.get("default")
    default = (
        "on" if raw_default is True else (raw_default if isinstance(raw_default, str) else None)
    )
    return {"levels": levels, "default": default, "can_disable": can_disable}
```

New:

```python
class ReasoningLevels(Struct, frozen=True):
    levels: tuple[str, ...] = ()
    default: str | None = None
    can_disable: bool = False


@dataclass(frozen=True)
class OllamaAnswer:
    parameter_size: object
    thinks: bool
    reasoning: ReasoningLevels


def _level_named(value: object) -> str | None:
    if value is True:
        return "on"
    return value if isinstance(value, str) else None


def thinking_to_levels(thinking: object) -> ReasoningLevels:
    if not isinstance(thinking, dict) or not isinstance(thinking.get("values"), list):
        return ReasoningLevels()
    values = thinking["values"]
    return ReasoningLevels(
        levels=tuple(level for value in values if (level := _level_named(value)) is not None),
        default=_level_named(thinking.get("default")),
        can_disable=any(value is False for value in values),
    )
```

The last method, `reasoning`, as card 501 leaves it. Old:

```python
    def reasoning(self, name: str) -> dict[str, Any]:
        if name in KNOWN_CLI_ADAPTERS:
            levels = KNOWN_CLI_ADAPTERS[name].reasoning_levels
            return {"levels": list(levels), "default": None, "can_disable": False}
        if name == "deterministic":
            return {"levels": [], "default": None, "can_disable": False}
        answer = self.answer(name)
        if answer is None:
            return {"levels": [], "default": None, "can_disable": False}
        return answer.reasoning
```

New:

```python
    def reasoning(self, name: str) -> ReasoningLevels:
        if name in KNOWN_CLI_ADAPTERS:
            return ReasoningLevels(KNOWN_CLI_ADAPTERS[name].reasoning_levels)
        answer = None if name == "deterministic" else self.answer(name)
        return ReasoningLevels() if answer is None else answer.reasoning
```

2. **`topologies/session/model_drivers/roster.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The models a session can be given: Ollama's, the installed drivers, and the deterministic one."""

from __future__ import annotations

import os
import shutil
import urllib.request

import msgspec
from substrate_language_models.ollama.connection import ollama_base_url

from topologies.session.model_drivers.cli_catalog import KNOWN_CLI_ADAPTERS
from topologies.session.model_drivers.cli_versions import CliVersions
from topologies.session.model_drivers.ollama_probe import OllamaProbe

_DETERMINISTIC = "deterministic"
_TAGS_TIMEOUT_S = 2
_PREFERRED = (
    "kimi-k2.7-code:cloud",
    "glm-5.2:cloud",
    "nemotron-3-super:cloud",
    "deepseek-v4-pro:cloud",
)


def _ollama_models() -> list[str]:
    try:
        with urllib.request.urlopen(  # noqa: S310 — Ollama's address
            f"{ollama_base_url()}/api/tags", timeout=_TAGS_TIMEOUT_S
        ) as response:
            tags = msgspec.json.decode(response.read())
        return sorted(str(model["name"]) for model in tags.get("models", []) if model.get("name"))
    except Exception:  # noqa: BLE001 — no Ollama: the drivers and the deterministic model still list
        return []


def _is_cloud(model: str) -> bool:
    tag = model.rsplit(":", 1)[-1] if ":" in model else ""
    return tag == "cloud" or tag.endswith("-cloud")


def _allowed_drivers() -> set[str]:
    named = os.environ.get("SUBSTRATE_CLI_ADAPTERS")
    if named is None:
        return set(KNOWN_CLI_ADAPTERS)
    return {name.strip() for name in named.split(",")}


def _installed_drivers() -> list[str]:
    allowed = _allowed_drivers()
    return sorted(
        name
        for name, driver in KNOWN_CLI_ADAPTERS.items()
        if name in allowed and driver.command and shutil.which(driver.command[0])
    )


def _default_model(ollama: list[str], drivers: list[str]) -> str:
    preferred = [model for model in _PREFERRED if model in ollama]
    return next(iter([*preferred, *drivers, *ollama]), _DETERMINISTIC)


def agent_models(versions: CliVersions, probe: OllamaProbe) -> dict[str, object]:
    ollama = _ollama_models()
    drivers = _installed_drivers()
    models = [*ollama, *drivers, _DETERMINISTIC]
    trees = {name: versions.probe(name) for name in drivers}
    return {
        "models": models,
        "cli": drivers,
        "reasoning_levels": {name: probe.reasoning(name) for name in models},
        "cli_login_supported": [name for name in drivers if KNOWN_CLI_ADAPTERS[name].login_command],
        "cli_versions": {name: tree for name, tree in trees.items() if tree.families},
        "ollama_cloud": [model for model in ollama if _is_cloud(model)],
        "ollama_local": [model for model in ollama if not _is_cloud(model)],
        "testing": [_DETERMINISTIC],
        "default": _default_model(ollama, drivers),
    }
```

3. **`tests/orchestration/drivers/test_roster_reasoning_levels.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The reasoning levels of each model: read from what Ollama reports, or from a driver's entry."""

from __future__ import annotations

import pytest

from topologies.session.model_drivers import roster
from topologies.session.model_drivers.cli_versions import CliVersions, VersionTree
from topologies.session.model_drivers.ollama_probe import OllamaProbe
from topologies.session.model_drivers.ollama_probe import ReasoningLevels
from topologies.session.model_drivers.ollama_probe import thinking_to_levels

NONE = ReasoningLevels()


@pytest.mark.parametrize(
    ("thinking", "levels"),
    [
        (
            {"values": [False, "low", "high", "max"], "default": "high"},
            ReasoningLevels(("low", "high", "max"), "high", can_disable=True),
        ),
        ({"values": [False, True], "default": True}, ReasoningLevels(("on",), "on", True)),
        ({"values": ["low", "high", "max"]}, ReasoningLevels(("low", "high", "max"))),
        ({"values": [False]}, ReasoningLevels(can_disable=True)),
        ({}, NONE),
        (None, NONE),
    ],
    ids=["named", "on-or-off", "always-on", "only-off", "no-values", "not-reported"],
)
def test_what_ollama_reports_becomes_levels(thinking: object, levels: ReasoningLevels) -> None:
    assert thinking_to_levels(thinking) == levels


@pytest.mark.parametrize(
    ("name", "levels"),
    [
        ("claude", ("low", "medium", "high", "xhigh", "max")),
        ("codex", ("minimal", "low", "medium", "high", "xhigh")),
        ("cursor-agent", ("low", "medium", "high")),
        ("deterministic", ()),
    ],
)
def test_a_driver_has_the_levels_of_its_entry(name: str, levels: tuple[str, ...]) -> None:
    assert OllamaProbe().reasoning(name) == ReasoningLevels(levels)


def test_a_model_is_asked_for_once(monkeypatch: pytest.MonkeyPatch) -> None:
    probe = OllamaProbe()
    asked: list[str] = []

    def shown(name: str) -> dict[str, object]:
        asked.append(name)
        return {"thinking": {"values": [False, "low", "high", "max"], "default": "high"}}

    monkeypatch.setattr(probe, "fetch", shown)
    levels = [probe.reasoning("gpt-oss:20b") for _time in range(2)]

    assert levels == [ReasoningLevels(("low", "high", "max"), "high", can_disable=True)] * 2
    assert asked == ["gpt-oss:20b"]


@pytest.mark.parametrize("shown", [{"thinking": {"values": [False]}}, {}])
def test_a_model_that_does_not_think_has_no_levels(
    monkeypatch: pytest.MonkeyPatch, shown: dict[str, object]
) -> None:
    probe = OllamaProbe()
    monkeypatch.setattr(probe, "fetch", lambda name: shown)

    assert probe.reasoning("codellama:13b").levels == ()


def test_a_probe_that_failed_is_asked_again(monkeypatch: pytest.MonkeyPatch) -> None:
    probe = OllamaProbe()
    asked: list[str] = []

    def unreachable(name: str) -> dict[str, object]:
        asked.append(name)
        raise OSError("connection refused")

    monkeypatch.setattr(probe, "fetch", unreachable)
    levels = [probe.reasoning("unreachable:latest") for _time in range(2)]

    assert levels == [NONE, NONE]
    assert asked == ["unreachable:latest", "unreachable:latest"]


def test_the_roster_has_the_levels_of_every_model(monkeypatch: pytest.MonkeyPatch) -> None:
    versions = CliVersions()
    monkeypatch.setattr("shutil.which", lambda command: f"/bin/{command}")
    monkeypatch.setattr(versions, "probe", lambda name: VersionTree((), None, "curated"))
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://127.0.0.1:9")
    monkeypatch.delenv("SUBSTRATE_CLI_ADAPTERS", raising=False)

    answer = roster.agent_models(versions, OllamaProbe())

    assert answer["reasoning_levels"] == {
        "claude": ReasoningLevels(("low", "medium", "high", "xhigh", "max")),
        "codex": ReasoningLevels(("minimal", "low", "medium", "high", "xhigh")),
        "cursor-agent": ReasoningLevels(("low", "medium", "high")),
        "deterministic": NONE,
    }
    assert answer["models"] == ["claude", "codex", "cursor-agent", "deterministic"]
```

4. **`tests/orchestration/drivers/test_ollama_probe_one_request.py`**. Old:

```python
from topologies.session.model_drivers.ollama_probe import OllamaProbe
```

New:

```python
from topologies.session.model_drivers.ollama_probe import OllamaProbe
from topologies.session.model_drivers.ollama_probe import ReasoningLevels
```

Old:

```python
    assert reasoning == {"levels": ["low", "high"], "default": "low", "can_disable": True}
```

New:

```python
    assert reasoning == ReasoningLevels(("low", "high"), "low", can_disable=True)
```

5. **`scripts/dead_code_baseline.json`**, below the entry of `topologies/session/model_drivers/context_window.py`, a new one:

```json
    {
      "file": "topologies/session/model_drivers/ollama_probe.py",
      "kind": "unused variable",
      "symbol": "can_disable",
      "note": "a field of the JSON answer of /api/models"
    },
```

**`scripts/baselines/names.json`**. The line goes:

```json
  "substrate-ui/topologies/session/model_drivers/roster.py": 2,
```

6. **`WORKING_AGREEMENT.md`**, the row of the probe. Old:

```
`OllamaAnswer`, `thinking_to_levels`. `OllamaProbe` alone
```

New:

```
`OllamaAnswer`, `ReasoningLevels`, `thinking_to_levels`. `OllamaProbe` alone
```

### Content assertions

- `sh -c '! grep -nE "^ +(import|from) " topologies/session/model_drivers/roster.py'`
- The answer has the shape the window reads:

```
OLLAMA_BASE_URL=http://127.0.0.1:9 SUBSTRATE_CLI_ADAPTERS= uv run --project . python -c '
import json
import msgspec
from topologies.session.model_drivers.cli_versions import CliVersions
from topologies.session.model_drivers.ollama_probe import OllamaProbe
from topologies.session.model_drivers.roster import agent_models
answer = json.loads(msgspec.json.encode(agent_models(CliVersions(), OllamaProbe())))
assert list(answer) == ["models", "cli", "reasoning_levels", "cli_login_supported", "cli_versions", "ollama_cloud", "ollama_local", "testing", "default"]
assert answer["reasoning_levels"] == {"deterministic": {"levels": [], "default": None, "can_disable": False}}
assert answer["default"] == "deterministic"
'
```

### Command exit codes

- `uv run --project . ruff check topologies tests/orchestration/drivers` returns 0
- `uv run --project . ruff format --check topologies tests/orchestration/drivers` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904 topologies/session/model_drivers/ollama_probe.py topologies/session/model_drivers/roster.py tests/orchestration/drivers/test_roster_reasoning_levels.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/model_drivers/ollama_probe.py topologies/session/model_drivers/roster.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/drivers tests/test_server.py tests/test_server_composition_111.py tests/test_server_session_tags.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_models_endpoint_lists_drivers_with_a_default` asks a served daemon for the roster.

## rules

- 14: one function asks Ollama, one finds the installed drivers, one picks the default, and `agent_models` puts the answer together.
- 16: the levels of a model have three known fields, and a type. The roster stays a dict, because it is the body of one answer and nothing in the program reads it.
- 19: the two places that catch every error say why; an Ollama that is down is a roster without its models.
- 21: each test asks one thing, and `fetch` alone is replaced, which is the network.

## done criteria

Neither module holds `Any` in a signature, and `roster.py` imports nothing inside a function.

## notes

`SUBSTRATE_CLI_ADAPTERS=` still lists no driver: an empty name is no driver's.

`OllamaAnswer` keeps its annotation. The annotations of both repositories come out after pass 6 (direction 27).

Each assertion of the old test file stands in the new one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two modules and their tests, one concept.
