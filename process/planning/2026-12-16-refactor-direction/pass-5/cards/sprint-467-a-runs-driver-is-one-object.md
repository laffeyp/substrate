---
id: 467
status: pending
phase: 5
pass_kind: finish
---

# Sprint 467 — a run's driver is one object

*Committed in substrate-ui.*

## scope

`run_driver` in `build_and_review_runs/start.py` gives a `RunDriver`: the driver's name, the tokens of its window, and what makes the driver of a worktree. It gave a function typed `Any` and a number, and the name came from the manifest beside them.

## prerequisites

- 407, 408 (change the imports of `start.py`)
- 451 (writes the row of `WORKING_AGREEMENT.md` this card quotes)
- 457 (gives `run_specification.py` its docstring)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/build_and_review_runs/start.py`, as cards 407 and 408 leave it
- `topologies/session/build_and_review_runs/run_specification.py`, as card 457 leaves it
- `topologies/session/model_drivers/responders.py`, `Responders.responder`
- `topologies/session/model_drivers/context_window.py`, `resolve_driver_context`
- `tests/test_app_cli_folder_115.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `start.start_build` and `start.start_review` keep their parameters; `from_manifest.py` and three test files call them.
- A driver is made once to find its window, from the session's workspace, and then for each worktree.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/build_and_review_runs/run_specification.py`
- `topologies/session/build_and_review_runs/start.py`
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`topologies/session/build_and_review_runs/run_specification.py`**. Old:

```python
"""What a run session is given: its worktree, the commit it starts from and its first message."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from topologies.session.events import UserMessage
from topologies.session.session_vocabulary.kinds import RUN_SLASH_SOURCE
```

New:

```python
"""What a run session is given: its driver, its worktree, the commit it starts from and its first
message."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from substrate_language_models.model_call import Responder
from topologies.session.events import UserMessage
from topologies.session.session_vocabulary.kinds import RUN_SLASH_SOURCE


class RunDriver:
    def __init__(
        self, name: str, context_tokens: int, for_worktree: Callable[[Path], Responder]
    ) -> None:
        self.name = name
        self.context_tokens = context_tokens
        self.for_worktree = for_worktree
```

2. **`topologies/session/build_and_review_runs/start.py`**, its imports. Old:

```python
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Any

from substrate_tools.background_tasks import TaskTable
from substrate_tools.tool import ToolContext
```

New:

```python
import uuid
from pathlib import Path

from substrate_language_models.model_call import Responder
from substrate_tools.background_tasks import TaskTable
from substrate_tools.tool import ToolContext
```

Old:

```python
from topologies.session.build_and_review_runs import review
from topologies.session.build_and_review_runs.run_table import RunTable
```

New:

```python
from topologies.session.build_and_review_runs import review
from topologies.session.build_and_review_runs.run_specification import RunDriver
from topologies.session.build_and_review_runs.run_table import RunTable
```

The function `run_driver`. Old:

```python
def run_driver(
    manifest: SessionManifest, responders: Responders, context_cache: DriverContextCache
) -> tuple[Callable[[Path], Any], int]:

    def driver_for(worktree: Path) -> Any:
        return responders.responder(
            manifest.driver, manifest.driver_params, workspace=str(worktree)
        )

    tokens, _ = resolve_driver_context(
        manifest.driver, driver_for(Path(manifest.workspace)), cache=context_cache
    )
    return driver_for, tokens
```

New:

```python
def run_driver(
    manifest: SessionManifest, responders: Responders, context_cache: DriverContextCache
) -> RunDriver:
    def for_worktree(worktree: Path) -> Responder:
        return responders.responder(
            manifest.driver, manifest.driver_params, workspace=str(worktree)
        )

    tokens, _source = resolve_driver_context(
        manifest.driver, for_worktree(Path(manifest.workspace)), cache=context_cache
    )
    return RunDriver(manifest.driver, tokens, for_worktree)
```

In `start_build`. Old:

```python
) -> tuple[str, str]:
    driver_for, tokens = run_driver(manifest, responders, context_cache)
```

New:

```python
) -> tuple[str, str]:
    driver = run_driver(manifest, responders, context_cache)
```

Old:

```python
        card=card,
        driver_for=driver_for,
        driver_name=manifest.driver,
        driver_context_tokens=tokens,
```

New:

```python
        card=card,
        driver_for=driver.for_worktree,
        driver_name=driver.name,
        driver_context_tokens=driver.context_tokens,
```

In `start_review`. Old:

```python
) -> list[str]:
    driver_for, tokens = run_driver(manifest, responders, context_cache)
```

New:

```python
) -> list[str]:
    driver = run_driver(manifest, responders, context_cache)
```

Old:

```python
        focus=focus,
        driver_for=driver_for,
        driver_name=manifest.driver,
        driver_context_tokens=tokens,
```

New:

```python
        focus=focus,
        driver_for=driver.for_worktree,
        driver_name=driver.name,
        driver_context_tokens=driver.context_tokens,
```

3. **`WORKING_AGREEMENT.md`**, the row of a run session, as card 451 leaves it. Old:

```
| A run session: `RunSpec` and `first_message`, `write_report`, `ReportTopology` |
```

New:

```
| A run session: `RunSpec`, `RunDriver` and `first_message`, `write_report`, `ReportTopology` |
```

### Content assertions

- `sh -c '! grep -nE "driver_for, tokens|def driver_for|Any" topologies/session/build_and_review_runs/start.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/build_and_review_runs` returns 0
- `uv run --project . ruff format --check topologies/session/build_and_review_runs` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,D100,D400 topologies/session/build_and_review_runs/start.py topologies/session/build_and_review_runs/run_specification.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/build_and_review_runs/start.py topologies/session/build_and_review_runs/run_specification.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session_runs tests/orchestration/test_modules_import_alone.py tests/test_app_cli_folder_115.py tests/test_reread_tables_characterization.py tests/test_run_routes_182.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_app_cli_folder_115.py` starts a build and two reviews through `start.py` and finds each driver at work in its own worktree.

## rules

- 15: a `RunDriver` is whole when it is built.
- 16: a driver is a `Responder`; what belongs to one driver is one object with typed fields, in the place of a tuple and a name read beside it.

## done criteria

The module `start.py` breaks no code of the standard.

## notes

Cards 469 and 470 hand the `RunDriver` on to the build and to the review. Until then `start.py` gives each its three parts.

`RunSpec` is the module's older `@dataclass` and stays until the annotations come out.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
