---
id: 467
status: pending
phase: 5
pass_kind: finish
---

# Sprint 467 — a build and a review are given their driver and their runs

*Committed in substrate-ui.*

## scope

`build.start_build` and `review.start_review` are given two objects in the place of eight arguments: a `RunDriver`, which makes the driver of a worktree, and a `CallerRuns`, which starts a run session in its caller's folders and holds it in the caller's table. What the two functions both did to start a session stands once, in `CallerRuns`.

## prerequisites

- 407, 408, 409 (change the imports of the modules and the two tests)
- 453, 456 (leave `build.py` and `review.py` as this card quotes them)
- 457 (gives `run_specification.py` its docstring)
- 465 (leaves `RunTable.start` as `CallerRuns` calls it)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/build_and_review_runs/build.py`, `review.py`, `start.py`
- `topologies/session/build_and_review_runs/run_table.py`, as card 465 leaves it
- `topologies/session/build_and_review_runs/run_specification.py`, as card 457 leaves it
- `topologies/session/session_management/session_creation/from_manifest.py`, the two partials of `start.py`
- `tests/orchestration/session_runs/test_build.py`, `test_review.py`
- `tests/test_app_cli_folder_115.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `start.start_build` and `start.start_review` keep their parameters; `from_manifest.py` and four tests call them.
- The branch, the worktree, the record, the ids and the configuration of a run stay. A driver is made for each worktree, after the worktree stands.
- An unknown style starts nothing.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/build_and_review_runs/run_specification.py`
- `topologies/session/build_and_review_runs/run_table.py`
- `topologies/session/build_and_review_runs/build.py`
- `topologies/session/build_and_review_runs/review.py`
- `topologies/session/build_and_review_runs/start.py`
- `tests/orchestration/session_runs/test_build.py` and `test_review.py`, the calls and the docstrings
- `WORKING_AGREEMENT.md`, two rows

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

2. **`topologies/session/build_and_review_runs/run_table.py`**, its imports. Old:

```python
from substrate_tools.tool import ToolContext
from topologies.session.turn_execution.runtime_setup import SESSION_PREDICATE_BUDGET_US
```

New:

```python
from substrate_tools.tool import ToolContext
from topologies.session.configuration import SessionConfig
from topologies.session.topology import SessionTopology
from topologies.session.turn_execution.runtime_setup import SESSION_PREDICATE_BUDGET_US
```

Old:

```python
from topologies.session.session_vocabulary.kinds import RunOutcome
from topologies.session.session_vocabulary.kinds import SessionEndReason
```

New:

```python
from topologies.session.session_vocabulary.kinds import RunOutcome
from topologies.session.session_vocabulary.kinds import RunRole
from topologies.session.session_vocabulary.kinds import SessionEndReason
```

Below `RunTable`. Old:

```python
        return [_end_of(held) for held in ended]


__all__ = [
    "HeldRun",
```

New:

```python
        return [_end_of(held) for held in ended]


class CallerRuns:
    def __init__(
        self,
        table: RunTable,
        parent: ParentLink,
        *,
        worktrees: Path,
        records: Path,
        tool_context: ToolContext | None = None,
    ) -> None:
        self._table = table
        self._parent = parent
        self._worktrees = worktrees
        self._records = records
        self._tool_context = tool_context

    def worktree_of(self, run_id: str) -> Path:
        return self._worktrees / run_id

    def start(self, run_id: str, name: str, role: RunRole, config: SessionConfig) -> None:
        root = self._records / run_id
        session = RunSession(session_id=config.session_id, role=role, record_root=str(root))
        topology = SessionTopology(config)
        self._table.start(
            self._parent, run_id, name, [session], topology, root, self._tool_context
        )


__all__ = [
    "CallerRuns",
    "HeldRun",
```

3. **`topologies/session/build_and_review_runs/build.py`**, its imports. Old:

```python
from substrate_tools.tool import Tool, ToolContext
from substrate import substrate_home
from topologies.session.topology import SessionTopology
from topologies.session.configuration import SessionConfig
from topologies.session.model_drivers.model_class import class_variant
from topologies.session.build_and_review_runs.run_specification import RunSpec
```

New:

```python
from substrate_tools.tool import Tool, ToolContext
from substrate import substrate_home
from topologies.session.configuration import SessionConfig
from topologies.session.model_drivers.model_class import class_variant
from topologies.session.build_and_review_runs.run_specification import RunDriver
from topologies.session.build_and_review_runs.run_specification import RunSpec
```

Old:

```python
from topologies.session.session_vocabulary.kinds import RunRole
from topologies.session.events import RunSession
from topologies.session.workspace_access.git_rules import make_worktree
from topologies.session.session_records.run_lineage.run_record import ParentLink
from topologies.session.build_and_review_runs.run_table import RunTable
from topologies.session.build_and_review_runs.run_tool import started_next
```

New:

```python
from topologies.session.session_vocabulary.kinds import RunRole
from topologies.session.workspace_access.git_rules import make_worktree
from topologies.session.build_and_review_runs.run_table import CallerRuns
from topologies.session.build_and_review_runs.run_tool import started_next
```

The function `start_build`, whole. New:

```python
def _head_of(worktree: Path) -> str:
    return subprocess.run(
        ["git", "-C", str(worktree), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def start_build(
    runs: CallerRuns,
    *,
    run_id: str,
    repo: Path,
    card: Card,
    driver: RunDriver,
    model_class: str,
    bundle: str | None,
    script: list[tuple[str, list[Any]]] | None = None,
    tasks: TaskTable | None = None,
) -> tuple[str, str]:
    tasks = tasks if tasks is not None else TaskTable(substrate_home() / "bash")
    branch = build_branch(run_id)
    worktree = make_worktree(Path(repo), branch, runs.worktree_of(run_id))
    specification = RunSpec(
        worktree=worktree,
        base=_head_of(worktree),
        first_message=first_message(card, branch),
        expected_branch=branch,
    )
    session_id = f"s_{run_id}"
    suite = file_and_shell_suite(
        worktree, owner=session_id, tasks=tasks, environment_exclusions=SUBSTRATE_LAUNCH_VARS
    )
    config = SessionConfig(
        driver=driver.for_worktree(worktree),
        driver_name=driver.name,
        driver_context_tokens=driver.context_tokens,
        seed="",
        tools={**CALCULATOR, **suite},
        session_id=session_id,
        workspace_path=str(worktree),
        bundle=bundle,
        role=class_variant(BUILD_ROLE, model_class),
        role_repo_root=worktree,
        model_class=model_class,
        script=script,
        run=specification,
        tasks=tasks,
    )
    runs.start(run_id, TOOL_NAME_BUILD, RunRole.WORKER, config)
    return run_id, branch
```

4. **`topologies/session/build_and_review_runs/review.py`**, its imports. Old:

```python
from topologies.session.topology import SessionTopology
from topologies.session.configuration import SessionConfig
from topologies.session.build_and_review_runs.run_specification import RunSpec
```

New:

```python
from topologies.session.configuration import SessionConfig
from topologies.session.build_and_review_runs.run_specification import RunDriver
from topologies.session.build_and_review_runs.run_specification import RunSpec
```

Old:

```python
from topologies.session.session_vocabulary.kinds import RunRole
from topologies.session.events import RunSession
from topologies.session.workspace_access.git_rules import make_detached_worktree
from topologies.session.session_records.run_lineage.run_record import ParentLink
from topologies.session.build_and_review_runs.run_table import RunTable
from topologies.session.build_and_review_runs.run_tool import started_next
```

New:

```python
from topologies.session.session_vocabulary.kinds import RunRole
from topologies.session.workspace_access.git_rules import make_detached_worktree
from topologies.session.build_and_review_runs.run_table import CallerRuns
from topologies.session.build_and_review_runs.run_tool import started_next
```

The function `start_review`, whole. New:

```python
def _read_only_suite(worktree: Path, session_id: str) -> dict[str, Tool]:
    suite = file_and_shell_suite(
        worktree,
        owner=session_id,
        tasks=TaskTable(substrate_home() / "bash"),
        environment_exclusions=SUBSTRATE_LAUNCH_VARS,
    )
    return {name: tool for name, tool in suite.items() if name in REVIEW_TOOLS}


def _start_reviewer(
    runs: CallerRuns, run_id: str, worktree: Path, driver: RunDriver, message: str
) -> None:
    session_id = f"s_{run_id}"
    config = SessionConfig(
        driver=driver.for_worktree(worktree),
        driver_name=driver.name,
        driver_context_tokens=driver.context_tokens,
        seed="",
        tools=_read_only_suite(worktree, session_id),
        session_id=session_id,
        workspace_path=str(worktree),
        run=RunSpec(
            worktree=worktree,
            base=_git(worktree, "rev-parse", "HEAD").strip(),
            first_message=message,
        ),
    )
    runs.start(run_id, TOOL_NAME_REVIEW, RunRole.REVIEWER, config)


def start_review(
    runs: CallerRuns,
    *,
    run_id: str,
    repo: Path,
    target: str,
    styles: list[str],
    focus: str,
    driver: RunDriver,
) -> list[str]:
    for style in styles:
        style_text(style)
    head, changed, diff = resolve_target(Path(repo), target)
    run_ids: list[str] = []
    for style in styles:
        reviewer_id = f"{run_id}-{style}"
        worktree = make_detached_worktree(Path(repo), head, runs.worktree_of(reviewer_id))
        message = first_message(style, target, changed, diff, focus)
        _start_reviewer(runs, reviewer_id, worktree, driver, message)
        run_ids.append(reviewer_id)
    return run_ids
```

5. **`topologies/session/build_and_review_runs/start.py`**, its imports. Old:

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
from topologies.session.build_and_review_runs.run_table import CallerRuns
from topologies.session.build_and_review_runs.run_table import RunTable
```

The rest of the file, from `def run_driver` to its end. New:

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


def runs_of(
    manifest: SessionManifest, runs: RunTable, tool_context: ToolContext | None
) -> CallerRuns:
    base = state_folders.sessions_base()
    return CallerRuns(
        runs,
        ParentLink(manifest.session_id),
        worktrees=base / "wt",
        records=base / "runs",
        tool_context=tool_context,
    )


def new_run_id() -> str:
    return f"r_{uuid.uuid4().hex[:12]}"


def start_build(
    manifest: SessionManifest,
    card: build.Card,
    tool_context: ToolContext | None = None,
    *,
    runs: RunTable,
    tasks: TaskTable,
    responders: Responders,
    ollama_probe: OllamaProbe,
    context_cache: DriverContextCache,
) -> tuple[str, str]:
    return build.start_build(
        runs_of(manifest, runs, tool_context),
        run_id=new_run_id(),
        repo=Path(manifest.workspace),
        card=card,
        driver=run_driver(manifest, responders, context_cache),
        model_class=ollama_probe.model_class(manifest.driver),
        bundle=manifest.bundle,
        tasks=tasks,
    )


def start_review(
    manifest: SessionManifest,
    target: str,
    styles: list[str],
    focus: str,
    tool_context: ToolContext | None = None,
    *,
    runs: RunTable,
    responders: Responders,
    context_cache: DriverContextCache,
) -> list[str]:
    return review.start_review(
        runs_of(manifest, runs, tool_context),
        run_id=new_run_id(),
        repo=Path(manifest.workspace),
        target=target,
        styles=styles,
        focus=focus,
        driver=run_driver(manifest, responders, context_cache),
    )
```

6. **`tests/orchestration/session_runs/test_build.py`**, its docstring. Old:

```python
"""Kernel sprint 332: Build (research r9 § 2, § 8.1). One task worked in its own worktree on a new
branch; only the task is required; whatever else the caller gives is laid out for the worker; the
report and branch come back; nothing is merged and nothing grades it."""
```

New:

```python
"""A build. One task worked in its own worktree on a new branch; only the task is required; whatever
else the caller gives is laid out for the worker; the report and branch come back; nothing is merged
and nothing grades it."""
```

Its imports. Old:

```python
from topologies.session.session_records.run_lineage.run_record import ParentLink
from topologies.session.build_and_review_runs.run_table import RunTable
```

New:

```python
from topologies.session.session_records.run_lineage.run_record import ParentLink
from topologies.session.build_and_review_runs.run_specification import RunDriver
from topologies.session.build_and_review_runs.run_table import CallerRuns
from topologies.session.build_and_review_runs.run_table import RunTable
```

In `_build`. Old:

```python
    run_id, branch = start_build(
        table,
        parent=CALLER,
        run_id="r_b",
        repo=repo,
        card=card,
        driver_for=lambda _wt: DeterministicResponder(seed=0),
        driver_name="deterministic",
        driver_context_tokens=8192,
        model_class=model_class,
        bundle=None,
        worktrees=tmp_path / "wt",
        records=tmp_path / "records",
        script=WRITE_AND_COMMIT if script is None else script,
    )
```

New:

```python
    run_id, branch = start_build(
        CallerRuns(table, CALLER, worktrees=tmp_path / "wt", records=tmp_path / "records"),
        run_id="r_b",
        repo=repo,
        card=card,
        driver=RunDriver("deterministic", 8192, lambda _wt: DeterministicResponder(seed=0)),
        model_class=model_class,
        bundle=None,
        script=WRITE_AND_COMMIT if script is None else script,
    )
```

7. **`tests/orchestration/session_runs/test_review.py`**, its docstring. Old:

```python
"""Kernel sprint 331: Review (research r9 § 8.3). One reviewer per style, each a run session in a
detached worktree at the target with read-only tools, for one turn; its reply is the review."""
```

New:

```python
"""A review. One reviewer per style, each a run session in a detached worktree at the target with
read-only tools, for one turn; its reply is the review."""
```

Its imports. Old:

```python
from topologies.session.session_records.run_lineage.run_record import ParentLink
from topologies.session.build_and_review_runs.run_table import RunTable
from topologies.session.build_and_review_runs.review import REVIEW_STYLES
```

New:

```python
from topologies.session.session_records.run_lineage.run_record import ParentLink
from topologies.session.build_and_review_runs.run_specification import RunDriver
from topologies.session.build_and_review_runs.run_table import CallerRuns
from topologies.session.build_and_review_runs.run_table import RunTable
from topologies.session.build_and_review_runs.review import REVIEW_STYLES
```

In `_start`. Old:

```python
    return start_review(
        table,
        parent=CALLER,
        run_id="r_rev",
        repo=repo,
        target=target,
        styles=styles,
        focus="the division",
        driver_for=lambda _wt: DeterministicResponder(seed=0),
        driver_name="deterministic",
        driver_context_tokens=8192,
        worktrees=tmp_path / "wt",
        records=tmp_path / "records",
    )
```

New:

```python
    return start_review(
        CallerRuns(table, CALLER, worktrees=tmp_path / "wt", records=tmp_path / "records"),
        run_id="r_rev",
        repo=repo,
        target=target,
        styles=styles,
        focus="the division",
        driver=RunDriver("deterministic", 8192, lambda _wt: DeterministicResponder(seed=0)),
    )
```

In `test_a_caller_starts_two_reviews_and_reads_both`. Old:

```python
        started = start_review(
            table,
            parent=ParentLink("s_caller"),
            run_id="r_c",
            repo=repo,
            target=target,
            styles=styles,
            focus=focus,
            driver_for=lambda _wt: DeterministicResponder(seed=0),
            driver_name="deterministic",
            driver_context_tokens=8192,
            worktrees=tmp_path / "wt",
            records=tmp_path / "records",
            ctx=ctx,
        )
```

New:

```python
        started = start_review(
            CallerRuns(
                table,
                ParentLink("s_caller"),
                worktrees=tmp_path / "wt",
                records=tmp_path / "records",
                tool_context=ctx,
            ),
            run_id="r_c",
            repo=repo,
            target=target,
            styles=styles,
            focus=focus,
            driver=RunDriver("deterministic", 8192, lambda _wt: DeterministicResponder(seed=0)),
        )
```

8. **`WORKING_AGREEMENT.md`**, the row of the starters. Old:

```
Interface: `run_driver`, `start_build`, `start_review`.
```

New:

```
Interface: `run_driver`, `runs_of`, `new_run_id`, `start_build`, `start_review`.
```

The row of the run table. Old:

```
`in_flight` and `stop_every_run(limit_seconds)`, over every held run);
```

New:

```
`in_flight` and `stop_every_run(limit_seconds)`, over every held run); `CallerRuns`, the runs of one caller, with the folders of their worktrees and records;
```

### Content assertions

- `sh -c '! git grep -nP "driver_for\b" -- topologies/session/build_and_review_runs tests/orchestration/session_runs'`
- `sh -c '! grep -nE "SessionTopology|RunSession\(" topologies/session/build_and_review_runs/build.py topologies/session/build_and_review_runs/review.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/build_and_review_runs tests/orchestration/session_runs` returns 0
- `uv run --project . ruff format --check topologies/session/build_and_review_runs tests/orchestration/session_runs` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,D100,D400 topologies/session/build_and_review_runs` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/build_and_review_runs/build.py topologies/session/build_and_review_runs/review.py topologies/session/build_and_review_runs/start.py topologies/session/build_and_review_runs/run_table.py topologies/session/build_and_review_runs/run_specification.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session_runs tests/orchestration/test_modules_import_alone.py tests/test_app_cli_folder_115.py tests/test_reread_tables_characterization.py tests/test_run_routes_182.py tests/test_quit_stops_runs.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_build.py` reads the branch, the report, the first message and the sources of the prompt from a build's record; `test_review.py` the same of two reviewers, and that an unknown style leaves no worktree. `test_app_cli_folder_115.py` finds each driver at work in its own worktree.

## rules

- 12: a session started, its record named and its run held: that was written in both modules, and changes for one reason.
- 14: the build takes nine arguments where it took fifteen, the review seven where it took thirteen; starting one reviewer is a step.
- 15: a `CallerRuns` joins a caller, its table and its folders, and starts runs in them.
- 16: a driver is a `Responder`.

## done criteria

`build_and_review_runs/` breaks no code of the standard.

## notes

The nine arguments of a build are what a caller may say about it; each is given by name.

`run_table.py` now loads the session's topology, which `build.py` and `review.py` loaded beside it. The topology does not load `run_table.py`: `SessionConfig.runs` is a Protocol.

`Card` and `RunSpec` are the modules' older `@dataclass`es and stay until the annotations come out.

Five modules and two tests are more than two files. The two functions change their parameters together with the classes they take, and no step between leaves the tree working.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One concept; the number of files has its reason under "notes".
