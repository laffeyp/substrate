---
id: 457
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 457 — a report is judged apart from git

*Committed in substrate-ui.*

## scope

`build_and_review_runs/report.py` and `run_specification.py` open with a docstring. `write_report` asks git for the state of the worktree in one step, and judges the outcome and writes the reply's notes in others that take values.

## prerequisites

- 451 (the one caller of `write_report` in the app)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/build_and_review_runs/report.py`
- `topologies/session/build_and_review_runs/run_specification.py`
- `tests/orchestration/session/test_defect_run_report_git_failure.py`
- `tests/orchestration/session_runs/test_run_session.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `write_report` keeps its name, its parameters and every text and field of the `ReportWritten` it gives.
- The note on git stands before the note on the handoff, each on a line of its own.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/build_and_review_runs/report.py`
- `topologies/session/build_and_review_runs/run_specification.py`

### Edits

**`topologies/session/build_and_review_runs/report.py`**, the whole file below its two license lines. New:

```python
"""The report of a run session: what its turn replied, what it changed in its worktree, and
whether it did what it was asked."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

from topologies.session.events import ReportWritten
from topologies.session.session_records.session_record import turn_replies
from topologies.session.session_vocabulary.kinds import ReturnReason
from topologies.session.session_vocabulary.kinds import RunOutcome

_OUTCOMES = {
    ReturnReason.REPLIED: RunOutcome.DONE,
    ReturnReason.MODEL_ERROR: RunOutcome.FAILED,
    ReturnReason.INTERRUPTED: RunOutcome.STOPPED,
}


class _Worktree:
    def __init__(self, path: Path, base: str) -> None:
        self.path = path
        self.failures: list[str] = []
        self.branch = self._git("rev-parse", "--abbrev-ref", "HEAD").strip() or None
        changed = self._git("diff", "--name-only", "-z", f"{base}..HEAD")
        self.committed = [name for name in changed.split("\0") if name]
        self.uncommitted = _uncommitted(self._git("status", "--porcelain", "-z"))
        self.commits = self._git("log", "--format=%h", f"{base}..HEAD").splitlines()

    def _git(self, *words: str) -> str:
        done = subprocess.run(
            ["git", "-C", str(self.path), *words], capture_output=True, text=True, check=False
        )
        if done.returncode == 0:
            return done.stdout
        failure = done.stderr.strip() or f"git {words[0]} exited {done.returncode}"
        if failure not in self.failures:
            self.failures.append(failure)
        return ""


def _uncommitted(status: str) -> list[str]:
    entries = iter(status.split("\0"))
    files: list[str] = []
    for entry in entries:
        if not entry:
            continue
        files.append(entry[3:])
        if "R" in entry[:2] or "C" in entry[:2]:
            next(entries, None)
    return files


def _git_note(worktree: _Worktree) -> str | None:
    if not worktree.failures:
        return None
    return f"[git could not read the worktree {worktree.path}: {'; '.join(worktree.failures)}]"


def _handoff_note(worktree: _Worktree, expected_branch: str | None) -> str | None:
    if expected_branch is None:
        return None
    problems: list[str] = []
    if worktree.branch != expected_branch:
        problems.append(f"expected branch {expected_branch!r}, found {worktree.branch!r}")
    if worktree.uncommitted:
        problems.append(f"uncommitted files: {', '.join(worktree.uncommitted)}")
    return f"[build handoff failed: {'; '.join(problems)}]" if problems else None


def write_report(
    reason: str,
    events: list[dict[str, Any]],
    *,
    worktree: Path,
    base: str,
    expected_branch: str | None = None,
) -> ReportWritten:
    replies = turn_replies(events)
    found = _Worktree(worktree, base)
    has_replied = reason == ReturnReason.REPLIED
    handoff_note = _handoff_note(found, expected_branch) if has_replied else None
    notes = [note for note in (_git_note(found), handoff_note) if note is not None]
    outcome = _OUTCOMES.get(ReturnReason(reason), RunOutcome.FAILED)
    if notes and outcome is RunOutcome.DONE:
        outcome = RunOutcome.FAILED
    reply = replies[-1][1] if replies else ""
    return ReportWritten(
        outcome=outcome,
        reply="\n".join([*([reply] if reply else []), *notes]),
        files=list(dict.fromkeys([*found.committed, *found.uncommitted])),
        branch=None if found.branch == "HEAD" else found.branch,
        commits=found.commits,
    )
```

**`topologies/session/build_and_review_runs/run_specification.py`**. Old:

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from topologies.session.events import UserMessage
```

New:

```python
"""What a run session is given: its worktree, the commit it starts from and its first message."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from topologies.session.events import UserMessage
```

### Content assertions

- `sh -c 'test "$(grep -c "subprocess.run" topologies/session/build_and_review_runs/report.py)" -eq 1'`

### Command exit codes

- `uv run --project . ruff check topologies/session/build_and_review_runs` returns 0
- `uv run --project . ruff format --check topologies/session/build_and_review_runs` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,D100,D400 topologies/session/build_and_review_runs/report.py topologies/session/build_and_review_runs/run_specification.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/build_and_review_runs/report.py topologies/session/build_and_review_runs/run_specification.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session_runs tests/orchestration/session/test_defect_run_report_git_failure.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_run_session.py` and `test_defect_run_report_git_failure.py` read reports of real worktrees: one with commits, one with files left over, one on the wrong branch and one git cannot read.

## rules

- 14: asking git, each note and the judgment are one function each.
- 15: `_Worktree` is whole once built, and holds git's failures beside what git said.
- 18: the notes and the outcome are worked out from values.

## done criteria

One place asks git, and the rest of the module only reads what it said.

## notes

Today a failure of git fails a run that had replied, and so does a bad handoff; one that stopped or failed keeps its outcome. A handoff is looked at only for a run that replied, whose outcome was done before it. So "a note fails a run that was done" says the same of both.

`RunSpec` keeps its `@dataclass`: the annotations come out of both repositories after pass 6 (direction 27).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
