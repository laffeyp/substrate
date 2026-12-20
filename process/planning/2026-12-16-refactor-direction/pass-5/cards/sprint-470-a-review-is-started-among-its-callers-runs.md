---
id: 470
status: pending
phase: 5
pass_kind: finish
---

# Sprint 470 — a review is started among its caller's runs

*Committed in substrate-ui.*

## scope

`review.start_review` is given a `CallerRuns` and a `RunDriver` in the place of eight arguments, as the build is. Starting one reviewer is a function of its own.

## prerequisites

- 407, 408, 409 (change the imports of `review.py` and `test_review.py`)
- 453, 456 (leave `review.py` as this card quotes it)
- 469 (gives `CallerRuns`, `runs_of` and `new_run_id`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/build_and_review_runs/review.py`, as card 456 leaves it
- `topologies/session/build_and_review_runs/start.py` and `run_table.py`, as card 469 leaves them
- `topologies/session/build_and_review_runs/run_specification.py`, as card 467 leaves it
- `tests/orchestration/session_runs/test_review.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `start.start_review` keeps its parameters.
- The worktree, the record, the ids and the configuration of a reviewer stay. Its driver is made after its worktree stands.
- An unknown style starts nothing.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/build_and_review_runs/review.py`
- `topologies/session/build_and_review_runs/start.py`, the one call of `review.start_review`
- `tests/orchestration/session_runs/test_review.py`, two calls, and the docstring

### Edits

1. **`topologies/session/build_and_review_runs/review.py`**, its imports. Old:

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

2. **`topologies/session/build_and_review_runs/start.py`**, the body of `start_review`. Old:

```python
    driver = run_driver(manifest, responders, context_cache)
    base = state_folders.sessions_base()
    return review.start_review(
        runs,
        parent=ParentLink(manifest.session_id),
        run_id=f"r_{uuid.uuid4().hex[:12]}",
        repo=Path(manifest.workspace),
        target=target,
        styles=styles,
        focus=focus,
        driver_for=driver.for_worktree,
        driver_name=driver.name,
        driver_context_tokens=driver.context_tokens,
        worktrees=base / "wt",
        records=base / "runs",
        ctx=tool_context,
    )
```

New:

```python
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

3. **`tests/orchestration/session_runs/test_review.py`**, its docstring. Old:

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

### Content assertions

- `sh -c '! git grep -nE "driver_for" -- topologies/session/build_and_review_runs tests/orchestration/session_runs'`
- `sh -c '! grep -nE "SessionTopology|RunSession" topologies/session/build_and_review_runs/review.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/build_and_review_runs tests/orchestration/session_runs` returns 0
- `uv run --project . ruff format --check topologies/session/build_and_review_runs tests/orchestration/session_runs` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,D100,D400 topologies/session/build_and_review_runs` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/build_and_review_runs/review.py topologies/session/build_and_review_runs/start.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session_runs tests/orchestration/test_modules_import_alone.py tests/test_app_cli_folder_115.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_review.py` reads two reviewers' records: the style, the focus and the diff in the first message, the report, and that an unknown style leaves no worktree. `test_app_cli_folder_115.py` starts two through `start.py` and finds each driver in its own worktree.

## rules

- 12: what a build and a review both do to start a session stands once, in `CallerRuns`.
- 14: the review takes seven arguments where it took thirteen; starting one reviewer is a step.

## done criteria

`build_and_review_runs/` breaks no code of the standard, and one place names the folders of a run.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module, one call of its caller and its test, one concept.
