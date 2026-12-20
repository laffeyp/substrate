---
id: 579
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 579 — a worktree is added in one place

*Committed in substrate-ui.*

## scope

In `topologies/session/workspace_access/git_rules.py` the worktree on a branch and the detached one are added by one function, which checks the repository, gives back a folder that is there already, and runs `git worktree add`. The same steps stood twice.

## prerequisites

- 552

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/workspace_access/git_rules.py`
- `tests/orchestration/workspace/test_workspace.py`, `test_defect_existing_branch.py`
- `tests/orchestration/session_runs/test_review.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A branch that exists is checked out, and one that does not is made from `HEAD`.
- A folder that is there already is given back, and git is not asked to add it.
- Each refusal has the text of today.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/workspace_access/git_rules.py`
- `tests/orchestration/workspace/test_workspace.py`, one test more

### Edits

1. **`git_rules.py`**, the function `make_worktree`. New, in its place:

```python
def _add_worktree(
    repo: Path, dest: Path, starting_at: Callable[[Path], tuple[tuple[str, ...], str]], words: str
) -> Path:
    repo = Path(repo).expanduser().resolve()
    dest = Path(dest).expanduser().resolve()
    if not repo.is_dir() or not is_inside_repository(repo):
        raise ValueError(f"{repo} is not a git repository")
    if dest.exists():
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    options, start = starting_at(repo)
    result = _git(repo, "worktree", "add", *options, str(dest), start)
    if result.returncode != 0:
        raise RuntimeError(f"git worktree add {dest}{words} failed: {result.stderr.strip()}")
    return dest


def make_worktree(repo: Path, branch: str, dest: Path) -> Path:
    def on_the_branch(found: Path) -> tuple[tuple[str, ...], str]:
        known = _git(found, "show-ref", "--verify", "--quiet", f"refs/heads/{branch}")
        return ((), branch) if known.returncode == 0 else (("-b", branch), "HEAD")

    return _add_worktree(repo, dest, on_the_branch, "")


def make_detached_worktree(repo: Path, ref: str, dest: Path) -> Path:
    return _add_worktree(repo, dest, lambda _: (("--detach",), ref), f" at {ref}")
```

2. The old `make_detached_worktree`, between `worktree_diff` and `session_worktree_diff`, goes.

3. Its imports. Old:

```python
import threading
from pathlib import Path
```

New:

```python
import threading
from collections.abc import Callable
from pathlib import Path
```

4. **`tests/orchestration/workspace/test_workspace.py`**, after `test_a_worktree_on_its_own_branch_and_its_diff`:

```python


def test_a_detached_worktree_stands_at_its_ref_and_is_given_back(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    ensure_repository(repo)
    place = tmp_path / "wt" / "r_2"

    added = make_detached_worktree(repo, "HEAD", place)

    assert _git(added, "rev-parse", "HEAD") == _git(repo, "rev-parse", "HEAD")
    assert _git(added, "branch", "--show-current") == ""
    assert make_detached_worktree(repo, "HEAD", place) == added
    with pytest.raises(RuntimeError, match="git worktree add .* at no_such_ref failed"):
        make_detached_worktree(repo, "no_such_ref", tmp_path / "wt" / "r_3")
```

and in its imports. Old:

```python
from topologies.session.workspace_access.git_rules import make_worktree
```

New:

```python
from topologies.session.workspace_access.git_rules import make_detached_worktree
from topologies.session.workspace_access.git_rules import make_worktree
```

### Content assertions

- `sh -c 'test "$(grep -c "is not a git repository" topologies/session/workspace_access/git_rules.py)" -eq 1'`

### Command exit codes

- `uv run --project . ruff check topologies/session/workspace_access/git_rules.py tests/orchestration/workspace/test_workspace.py` returns 0
- `uv run --project . ruff format --check topologies/session/workspace_access/git_rules.py tests/orchestration/workspace/test_workspace.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/workspace_access/git_rules.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/workspace_access/git_rules.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/workspace tests/orchestration/session_runs/test_review.py tests/orchestration/session_runs/test_build.py tests/test_session_diff_412.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_defect_existing_branch.py` adds a worktree on a branch that exists, and the new test a detached one, both with git itself.

## rules

- 12: two copies that change for one reason, how git adds a worktree, are one.
- 13: what differs is handed in as a function.

## done criteria

`git worktree add` stands once in the app's Python.

## notes

The branch is looked up only when a worktree is to be made, as today, which is why it is asked through a function and not before.

The locks by path at the top of the module are shared by every thread of the program on purpose: two sessions that open one folder must wait for each other. They stay.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its test, one concept.
