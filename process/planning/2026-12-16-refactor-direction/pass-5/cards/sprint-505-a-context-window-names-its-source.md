---
id: 505
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 505 — a context window names its source

*Committed in substrate-ui.*

## scope

In `model_drivers/context_window.py` the seven words for where a window came from are the members of `ContextSource`. The module imports at its top, its docstring says what it does without a section number, and each step of the lookup is one function.

## prerequisites

- 407 (changes the imports of the module and of its test)
- 463 (changes `test_context_window.py`)
- 503 (changes `scripts/dead_code_baseline.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/model_drivers/context_window.py`
- `tests/orchestration/drivers/test_context_window.py`, `test_context_tokens_cache.py`, `test_command_line_context_tokens.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The order of the sources, the documented table and the default stay.
- An answer is kept for 60 seconds from the moment the model was asked. Reading it does not keep it longer.
- `SessionStarted.driver_context_source` holds the words it holds today.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/model_drivers/context_window.py`
- `tests/orchestration/drivers/test_context_window.py`, by the command
- `scripts/dead_code_baseline.json`, one entry
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`topologies/session/model_drivers/context_window.py`**, its docstring, lines 3–20. Old:

```python
"""A CLI driver's context window, resolved in order (session vocabulary § S.9).

1. **Live.** The harness reports it on a call (Claude Code's `modelUsage.contextWindow`); the
   model step records it on `ModelReply.usage.context_window`, and later steps budget on it.
2. **The CLI's own settings.** Codex's `model_context_window` in `$CODEX_HOME/config.toml`.
3. **Documented.** The model's input limit from its maker's documentation, below, keyed by the id
   the session passes with `--model` or `-m` (or Codex's configured `model`).
4. **Substrate's config.** `[driver.<name>].context_tokens` in `~/.substrate/config.toml`.
5. **Default.** 100,000.

Steps 2 to 5 run at session open; `SessionStarted.driver_context_source` names the one that
answered. Where a page states a maximum input below the context window, the input limit is used:
the budget is for the prompt.

`resolve_driver_context` picks the window for a driver's Responder: a deterministic one is fixed, a
Responder that can introspect is asked (the answer kept 60 s in a `DriverContextCache`), anything
else takes steps 2 to 5.
"""
```

New:

```python
"""The context window of a session's model, and the source that gave it.

A deterministic Responder has a fixed window, and a Responder that can be asked is asked. For any
other, the first of these that knows answers, when the session opens:

1. The program's own settings: Codex's `model_context_window` in `$CODEX_HOME/config.toml`.
2. The maker's documentation: the table below, by the model's id. Where a page states a most input
   below the window, the table holds the input, because the budget is for the prompt.
3. Substrate's settings: `[driver.<name>].context_tokens` in `~/.substrate/config.toml`.
4. The default, 100,000.

A program that reports its window on a call is believed from then on: the model step records it on
`ModelReply.usage.context_window`, and later steps budget on it.
"""
```

Lines 24–29. Old:

```python
import os
import time
import tomllib
from collections.abc import Sequence
from pathlib import Path
from typing import Final
```

New:

```python
import os
import time
import tomllib
from collections.abc import Sequence
from enum import StrEnum
from pathlib import Path
from typing import Final

from substrate import substrate_home
```

The blank line below it, which parted the two groups of imports, goes. Lines 36–42. Old:

```python
CONTEXT_SOURCE_LIVE: Final[str] = "live"
CONTEXT_SOURCE_CLI_SETTINGS: Final[str] = "cli_settings"
CONTEXT_SOURCE_DOCUMENTED: Final[str] = "documented"
CONTEXT_SOURCE_CONFIG: Final[str] = "config"
CONTEXT_SOURCE_DEFAULT: Final[str] = "default"
CONTEXT_SOURCE_PROBED: Final[str] = "probed"
CONTEXT_SOURCE_FIXED: Final[str] = "fixed"

```

New:

```python

class ContextSource(StrEnum):
    LIVE = "live"
    CLI_SETTINGS = "cli_settings"
    DOCUMENTED = "documented"
    CONFIG = "config"
    DEFAULT = "default"
    PROBED = "probed"
    FIXED = "fixed"


```

Lines 112–153, from `def _codex_settings` to the end of `resolve_cli_context`. New:

```python
def _toml_of(path: Path) -> dict[str, object]:
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return {}


def _codex_settings(codex_home: Path | None) -> dict[str, object]:
    home = codex_home or Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    return _toml_of(home / "config.toml")


def _tokens_in(value: object) -> int | None:
    return value if isinstance(value, int) and value > 0 else None


def _configured_tokens(driver_name: str, config_path: Path) -> int | None:
    drivers = _toml_of(config_path).get("driver")
    settings = drivers.get(driver_name) if isinstance(drivers, dict) else None
    return _tokens_in(settings.get("context_tokens")) if isinstance(settings, dict) else None


def resolve_cli_context(
    driver_name: str,
    command: Sequence[str],
    *,
    config_path: Path,
    codex_home: Path | None = None,
) -> tuple[int, ContextSource]:
    own_settings = _codex_settings(codex_home) if driver_name == "codex" else {}
    own_tokens = _tokens_in(own_settings.get("model_context_window"))
    if own_tokens is not None:
        return own_tokens, ContextSource.CLI_SETTINGS
    named = model_from_command(command)
    model = named if named is not None else own_settings.get("model")
    if isinstance(model, str) and model in DOCUMENTED_CONTEXT_WINDOWS:
        return DOCUMENTED_CONTEXT_WINDOWS[model][0], ContextSource.DOCUMENTED
    configured = _configured_tokens(driver_name, config_path)
    if configured is not None:
        return configured, ContextSource.CONFIG
    return DEFAULT_CLI_CONTEXT_TOKENS, ContextSource.DEFAULT
```

Lines 171–201, `resolve_driver_context`. New:

```python
def _probed_tokens(
    responder: ModelIntrospection, key: tuple[str, str], cache: DriverContextCache, clock: float
) -> int | None:
    kept = cache.get(key, clock)
    if kept is not None:
        return kept
    try:
        tokens = int(responder.context_tokens())
    except (ContextLengthUnknownError, IntrospectionUnavailableError):
        return None
    cache.put(key, clock, tokens)
    return tokens


def resolve_driver_context(
    driver_name: str,
    responder: Responder,
    *,
    config_path: Path | None = None,
    now: float | None = None,
    cache: DriverContextCache,
) -> tuple[int, ContextSource]:
    if isinstance(responder, DeterministicResponder):
        return _DETERMINISTIC_CONTEXT_TOKENS, ContextSource.FIXED
    if isinstance(responder, ModelIntrospection):
        key = (type(responder).__name__, responder.model or driver_name)
        clock = now if now is not None else time.monotonic()
        tokens = _probed_tokens(responder, key, cache, clock)
        if tokens is not None:
            return tokens, ContextSource.PROBED
    command = responder.command if isinstance(responder, CommandMetadata) else ()
    config = config_path or substrate_home() / "config.toml"
    return resolve_cli_context(driver_name, command or (), config_path=config)
```

2. The test:

```
perl -0pi -e 's/(from topologies\.session\.model_drivers\.context_window import )CONTEXT_SOURCE_CLI_SETTINGS\n(?:from topologies\.session\.model_drivers\.context_window import CONTEXT_SOURCE_\w+\n)+/$1ContextSource\n/; s/\bCONTEXT_SOURCE_(\w+)/ContextSource.$1/g' tests/orchestration/drivers/test_context_window.py
uv run --project . ruff format tests/orchestration/drivers/test_context_window.py
```

3. **`scripts/dead_code_baseline.json`**, in the entry of `topologies/session/model_drivers/context_window.py`. Old:

```json
      "symbol": "CONTEXT_SOURCE_LIVE",
```

New:

```json
      "symbol": "LIVE",
```

4. **`WORKING_AGREEMENT.md`**, the row of a driver's context window. Old:

```
Hides the five sources and their order,
```

New:

```
`ContextSource` names the source that answered. Hides the five sources and their order,
```

### Content assertions

- `sh -c '! git grep -n "CONTEXT_SOURCE_" -- "*.py" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `sh -c '! grep -nE "§|^ +from " topologies/session/model_drivers/context_window.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/model_drivers tests/orchestration/drivers` returns 0
- `uv run --project . ruff format --check topologies/session/model_drivers tests/orchestration/drivers` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904 topologies/session/model_drivers/context_window.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/model_drivers/context_window.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/drivers tests/orchestration/prompts/test_defect_model_named_by_command.py tests/orchestration/prompts/test_compaction_follows_the_window.py tests/orchestration/session/test_session_owners.py tests/orchestration/session/test_session_started_instrument.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_context_tokens_cache.py` asks three times within 60 seconds and once after, and counts the requests.

## rules

- 12: one function reads a TOML file that may be missing or broken; two did.
- 14: each source has its function, and the two that resolve say the order.
- 16: the sources are an `Enum`, and a record holds the same word.
- 19: a settings file that cannot be read is one that says nothing, and the next source answers.

## done criteria

Every answer names its source by a member of `ContextSource`.

## notes

`LIVE` is a word of the five sources that nothing writes: the live window stands on `ModelReply`. It was in the baseline of dead names as a constant and stays there as a member.

`driver_name == "codex"` is the one question about a name. Only Codex has a settings file that Substrate reads.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its test, one concept.
