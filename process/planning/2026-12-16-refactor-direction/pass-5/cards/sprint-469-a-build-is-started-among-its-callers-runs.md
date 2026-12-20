---
id: 469
status: pending
phase: 5
pass_kind: finish
---

# Sprint 469 — a build is started among its caller's runs

*Committed in substrate-ui.*

## scope

`build.start_build` is given a `CallerRuns` and a `RunDriver` in the place of eight arguments. A `CallerRuns`, in `run_table.py`, starts a run session in its caller's folders and holds it in the caller's table.

## prerequisites

- 407, 408, 409 (change the imports of `build.py` and `test_build.py`)
- 453, 456 (leave `build.py` as this card quotes it)
- 465 (leaves `RunTable.start` as `CallerRuns` calls it)
- 467 (gives `RunDriver`, and leaves `start.py` as this card quotes it)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/build_and_review_runs/build.py`, as card 456 leaves it
- `topologies/session/build_and_review_runs/run_table.py`, as card 465 leaves it
- `topologies/session/build_and_review_runs/start.py` and `run_specification.py`, as card 467 leaves them
- `tests/orchestration/session_runs/test_build.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `start.start_build` keeps its parameters.
- The branch, the worktree, the record, the ids and the configuration of a build stay. Its driver is made after the worktree stands.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/build_and_review_runs/run_table.py`
- `topologies/session/build_and_review_runs/build.py`
- `topologies/session/build_and_review_runs/start.py`, the one call of `build.start_build`, with what it needs
- `tests/orchestration/session_runs/test_build.py`, the one call, and the docstring
- `WORKING_AGREEMENT.md`, two rows

### Edits

1. **`topologies/session/build_and_review_runs/run_table.py`**, its imports. Old:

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

2. **`topologies/session/build_and_review_runs/build.py`**, its imports. Old:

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

3. **`topologies/session/build_and_review_runs/start.py`**. Old:

```python
from topologies.session.build_and_review_runs.run_specification import RunDriver
from topologies.session.build_and_review_runs.run_table import RunTable
```

New:

```python
from topologies.session.build_and_review_runs.run_specification import RunDriver
from topologies.session.build_and_review_runs.run_table import CallerRuns
from topologies.session.build_and_review_runs.run_table import RunTable
```

Below `run_driver`. Old:

```python
    return RunDriver(manifest.driver, tokens, for_worktree)
```

New:

```python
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
```

The body of `start_build`. Old:

```python
    driver = run_driver(manifest, responders, context_cache)
    base = state_folders.sessions_base()
    return build.start_build(
        runs,
        parent=ParentLink(manifest.session_id),
        run_id=f"r_{uuid.uuid4().hex[:12]}",
        repo=Path(manifest.workspace),
        card=card,
        driver_for=driver.for_worktree,
        driver_name=driver.name,
        driver_context_tokens=driver.context_tokens,
        model_class=ollama_probe.model_class(manifest.driver),
        bundle=manifest.bundle,
        worktrees=base / "wt",
        records=base / "runs",
        ctx=tool_context,
        tasks=tasks,
    )
```

New:

```python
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
```

4. **`tests/orchestration/session_runs/test_build.py`**, its docstring. Old:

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

5. **`WORKING_AGREEMENT.md`**, the row of the starters. Old:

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

- `sh -c '! grep -nE "driver_for|SessionTopology|RunSession" topologies/session/build_and_review_runs/build.py'`
- `sh -c '! grep -nE "driver_for" tests/orchestration/session_runs/test_build.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/build_and_review_runs tests/orchestration/session_runs` returns 0
- `uv run --project . ruff format --check topologies/session/build_and_review_runs tests/orchestration/session_runs` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,D100,D400 topologies/session/build_and_review_runs` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/build_and_review_runs/build.py topologies/session/build_and_review_runs/start.py topologies/session/build_and_review_runs/run_table.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session_runs tests/orchestration/test_modules_import_alone.py tests/test_app_cli_folder_115.py tests/test_reread_tables_characterization.py tests/test_run_routes_182.py tests/test_quit_stops_runs.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_build.py` reads the branch, the report, the first message and the sources of the prompt from a build's record. `test_run_routes_182.py` and `test_reread_tables_characterization.py` start one through `start.py`.

## rules

- 14: the build takes nine arguments where it took fifteen; finding its first commit is a step.
- 15: a `CallerRuns` joins a caller, its table and its folders, and starts runs in them.

## done criteria

`build.py` names neither the run table nor the topology of a session.

## notes

The nine arguments of a build are what a caller may say about it; each but the first is given by name.

`run_table.py` now loads the session's topology, which `build.py` and `review.py` load beside it. The topology does not load `run_table.py`: `SessionConfig.runs` is a Protocol.

`Card` is the module's older `@dataclass` and stays until the annotations come out.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two modules, one call of a caller and one of a test, one concept.
