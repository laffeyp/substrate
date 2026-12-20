---
id: 570
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 570 — each driver parameter has its check

*Committed in substrate-ui.*

## scope

In `topologies/session/session_management/session_catalog/manifest_edits.py` the parameters a driver takes are a table from each key to the function that checks its value. `set_driver_params`, of complexity 18, asks for the session, checks and writes. An unknown session is refused in one place. `set_language` takes its boolean by name.

## prerequisites

- 427, 428 (change `daemon/sessions/routes_edit.py` and an import here)
- 569 (leaves `SessionCatalog.update`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_management/session_catalog/manifest_edits.py`, as card 427 leaves it
- `topologies/session/model_drivers/responders.py`, `DriverParamKey`
- `daemon/sessions/routes_edit.py`, the call of `set_language`
- `tests/orchestration/registry/test_registry_consolidated.py`, `tests/test_server_session_driver_params.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- An unknown session is refused before any value is checked, and an unknown key before any known one.
- The values are checked in the order of the table, and each refusal has the text of today.
- What is accepted today is accepted.

## artifact contract

### Files created

- `tests/orchestration/registry/test_driver_parameters.py`

### Files modified

- `topologies/session/session_management/session_catalog/manifest_edits.py`
- `daemon/sessions/routes_edit.py`, one argument
- `scripts/complexity_baseline.json`, one entry goes; `scripts/baselines/names.json`, one number

### Edits

1. **`tests/orchestration/registry/test_driver_parameters.py`**, new. It is written and run first, on the code as it stands, where all its cases pass:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that each driver parameter is taken or refused, and in which words."""

from __future__ import annotations

from pathlib import Path

import pytest

from support.registry_build import make_registry
from topologies.session.session_management.sessions import Sessions

SESSION = "s_driver"


@pytest.fixture
def sessions(tmp_path: Path) -> Sessions:
    registry = make_registry(base=tmp_path / "sessions")
    registry.catalog.create(
        session_id=SESSION,
        name=None,
        driver="deterministic",
        workspace=str(tmp_path),
        workspace_shape="flat",
        bundle=None,
        seed="",
        make_repository=False,
    )
    return registry


@pytest.mark.parametrize(
    "given",
    [
        {},
        {"think": False, "cache_layout": True},
        {"max_tokens": 0, "num_ctx": 1, "timeout": 0.5},
        {"timeout": 30, "driver_version": ""},
        {"script": []},
        {"script": [["bash", []]], "reasoning_effort": "x-high"},
    ],
)
def test_a_good_parameter_is_kept_as_given(sessions: Sessions, given: dict[str, object]) -> None:
    kept = sessions.manifest_edits.set_driver_params(SESSION, given)

    assert kept.driver_params == given


@pytest.mark.parametrize(
    ("given", "words"),
    [
        ({"think": 1}, "driver_params.think must be a bool; got int"),
        ({"cache_layout": "on"}, "driver_params.cache_layout must be a bool; got str"),
        ({"max_tokens": True}, "driver_params.max_tokens must be numeric, not bool"),
        ({"max_tokens": 1.5}, "driver_params.max_tokens must be int; got float"),
        ({"max_tokens": -1}, "driver_params.max_tokens must be ≥ 0; got -1"),
        ({"num_ctx": 0}, "driver_params.num_ctx must be ≥ 1; got 0"),
        ({"timeout": "9"}, "driver_params.timeout must be int|float; got str"),
        ({"timeout": 0}, "driver_params.timeout must be > 0; got 0"),
        ({"driver_version": True}, "driver_params.driver_version must be str; got bool"),
        ({"script": True}, "driver_params.script must be numeric, not bool"),
        ({"script": "bash"}, "driver_params.script must be list; got str"),
        ({"script": [["bash"]]}, "driver_params.script must be a list of [tool, args] pairs"),
        ({"reasoning_effort": 3}, "driver_params.reasoning_effort must be str; got int"),
        (
            {"reasoning_effort": "High"},
            "driver_params.reasoning_effort must match [a-z][a-z0-9-]{0,15}; got 'High'",
        ),
        ({"think": 1, "max_tokens": -1}, "driver_params.think must be a bool; got int"),
    ],
)
def test_a_bad_parameter_is_refused_in_its_words(
    sessions: Sessions, given: dict[str, object], words: str
) -> None:
    with pytest.raises(ValueError) as refused:  # noqa: PT011 — the whole text is compared below
        sessions.manifest_edits.set_driver_params(SESSION, given)

    assert str(refused.value) == words


def test_an_unknown_key_is_refused_before_a_bad_value(sessions: Sessions) -> None:
    with pytest.raises(ValueError, match=r"driver_params: unknown keys \['speed'\]; allowed: \["):
        sessions.manifest_edits.set_driver_params(SESSION, {"think": 1, "speed": 2})


def test_an_unknown_session_is_refused_before_its_values(sessions: Sessions) -> None:
    with pytest.raises(KeyError, match="unknown session_id 's_none'"):
        sessions.manifest_edits.set_driver_params("s_none", {"think": 1})
```

2. **`manifest_edits.py`**, the whole file below its two license lines. New:

```python
"""The settings a person may change on a session, each checked and written through the catalog."""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from typing import Any, Final

from topologies.session.model_drivers.responders import DriverParamKey
from topologies.session.prompt_assembly.guidance_bundles.bundles import load_bundle
from topologies.session.session_management.session_catalog.catalog import SessionCatalog
from topologies.session.session_management.session_catalog.manifest import SessionManifest
from topologies.session.session_management.session_catalog.manifest import check_controls

type _Check = Callable[[DriverParamKey, object], None]

_EFFORT_LEVEL = re.compile(r"[a-z][a-z0-9-]{0,15}")


def _refusal(key: DriverParamKey, rule: str) -> ValueError:
    return ValueError(f"driver_params.{key} must {rule}")


def _check_flag(key: DriverParamKey, value: object) -> None:
    if not isinstance(value, bool):
        raise _refusal(key, f"be a bool; got {type(value).__name__}")


def _text_of(key: DriverParamKey, value: object) -> str:
    if not isinstance(value, str):
        raise _refusal(key, f"be str; got {type(value).__name__}")
    return value


def _check_text(key: DriverParamKey, value: object) -> None:
    _text_of(key, value)


def _check_level(key: DriverParamKey, value: object) -> None:
    level = _text_of(key, value)
    if not _EFFORT_LEVEL.fullmatch(level):
        raise _refusal(key, f"match {_EFFORT_LEVEL.pattern}; got {level!r}")


def _held_as[Kind](key: DriverParamKey, value: object, *kinds: type[Kind]) -> Kind:
    if isinstance(value, bool):
        raise _refusal(key, "be numeric, not bool")
    if not isinstance(value, kinds):
        names = "|".join(kind.__name__ for kind in kinds)
        raise _refusal(key, f"be {names}; got {type(value).__name__}")
    return value


def _whole_number_from(least: int) -> _Check:
    def check(key: DriverParamKey, value: object) -> None:
        number = _held_as(key, value, int)
        if number < least:
            raise _refusal(key, f"be ≥ {least}; got {number}")

    return check


def _check_seconds(key: DriverParamKey, value: object) -> None:
    seconds = _held_as(key, value, int, float)
    if seconds <= 0:
        raise _refusal(key, f"be > 0; got {seconds}")


def _is_tool_call(step: object) -> bool:
    return (
        isinstance(step, list)
        and len(step) == 2
        and isinstance(step[0], str)
        and isinstance(step[1], list)
    )


def _check_script(key: DriverParamKey, value: object) -> None:
    if not all(_is_tool_call(step) for step in _held_as(key, value, list)):
        raise _refusal(key, "be a list of [tool, args] pairs")


_CHECKS: Final[dict[DriverParamKey, _Check]] = {
    DriverParamKey.THINK: _check_flag,
    DriverParamKey.MAX_TOKENS: _whole_number_from(0),
    DriverParamKey.TIMEOUT: _check_seconds,
    DriverParamKey.CONTEXT_LENGTH: _whole_number_from(1),
    DriverParamKey.DRIVER_VERSION: _check_text,
    DriverParamKey.CACHE_LAYOUT: _check_flag,
    DriverParamKey.SCRIPT: _check_script,
    DriverParamKey.REASONING_EFFORT: _check_level,
}


def _check_driver_settings(given: Mapping[str, Any]) -> None:
    allowed = {key.value for key in _CHECKS}
    unknown = set(given) - allowed
    if unknown:
        raise ValueError(
            f"driver_params: unknown keys {sorted(unknown)}; allowed: {sorted(allowed)}"
        )
    for key, check in _CHECKS.items():
        if key in given:
            check(key, given[key])


class ManifestEdits:
    def __init__(self, catalog: SessionCatalog) -> None:
        self._catalog = catalog

    def set_tools(self, session_id: str, tools: tuple[str, ...] | None) -> SessionManifest:
        return self._catalog.update(session_id, tools=tools)

    def set_per_turn(self, session_id: str, per_turn: str) -> SessionManifest:
        return self._catalog.update(session_id, per_turn=per_turn)

    def set_driver_params(self, session_id: str, params: dict[str, Any] | None) -> SessionManifest:
        self._refuse_unknown(session_id)
        if params is not None:
            _check_driver_settings(params)
        return self._catalog.update(session_id, driver_params=params)

    def set_bundle(self, session_id: str, bundle: str | None) -> SessionManifest:
        self._refuse_unknown(session_id)
        if bundle is not None:
            load_bundle(bundle)
        return self._catalog.update(session_id, bundle=bundle)

    def set_controls(
        self,
        session_id: str,
        *,
        length: str | None,
        tone: str | None,
        handoff: str | None = None,
    ) -> SessionManifest:
        self._refuse_unknown(session_id)
        check_controls(length, tone, handoff)
        return self._catalog.update(session_id, length=length, tone=tone, handoff=handoff)

    def set_language(self, session_id: str, *, language: bool) -> SessionManifest:
        return self._catalog.update(session_id, language=language)

    def set_driver(self, session_id: str, driver: str) -> SessionManifest:
        return self._catalog.update(session_id, driver=driver)

    def _refuse_unknown(self, session_id: str) -> None:
        if self._catalog.get(session_id) is None:
            raise KeyError(f"unknown session_id {session_id!r}")
```

3. **`daemon/sessions/routes_edit.py`**. Old:

```python
manifest_edits.set_language(session_id, lang)
```

New:

```python
manifest_edits.set_language(session_id, language=lang)
```

4. `uv run --project . ruff format` on the three files, then `uv run --project . python scripts/check_complexity.py --prune`. The entry of `ManifestEdits.set_driver_params` goes, and no other.

5. **`scripts/baselines/names.json`**. Old:

```json
  "substrate-ui/topologies/session/session_management/session_catalog/manifest_edits.py": 3,
```

New:

```json
  "substrate-ui/topologies/session/session_management/session_catalog/manifest_edits.py": 2,
```

### Content assertions

- `sh -c '! grep -n "manifest_edits.py" scripts/complexity_baseline.json'`
- `sh -c '! grep -nE "cast\(" topologies/session/session_management/session_catalog/manifest_edits.py'`

### Command exit codes

- `uv run --project . ruff check topologies daemon tests/orchestration/registry` returns 0
- `uv run --project . ruff format --check topologies daemon tests/orchestration/registry` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,PT011 topologies/session/session_management/session_catalog/manifest_edits.py tests/orchestration/registry/test_driver_parameters.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_management/session_catalog/manifest_edits.py tests/orchestration/registry/test_driver_parameters.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/registry tests/test_server_session_driver_params.py tests/test_server_session_patch.py tests/test_server_session_patch_per_turn.py tests/test_server_session_patch_tools.py tests/test_server_session_patch_bundle.py tests/orchestration/session/test_handoff_control.py tests/orchestration/prompts/test_length_tone_controls.py -q -p no:cacheprovider` returns 0

## observation contract

The new test compares the whole text of fifteen refusals, on the old code and on the new.

## rules

- 12: `SessionCatalog.update` refuses an unknown session with the same words, so the four edits that check nothing else leave it to the catalog.
- 13: the checks are a table of functions, where a chain of tests asked each value which key it was for.
- 14: no boolean is given by place.

## done criteria

Adding a driver parameter is one line of the table and, where its rule is new, one function.

## notes

A script given as a boolean is refused as "numeric, not bool", which is what it is told today. The card keeps the words.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, its test, one argument of a caller and two baselines, one concept.
