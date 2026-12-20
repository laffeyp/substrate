---
id: 892
status: pending
phase: 5
pass_kind: functional
---

# Sprint 892 — the complexity check reads every script, and fails when a folder gives none

*Committed in substrate-ui.*

## scope

`check_complexity.py` reads `scripts/` with all its subfolders, so the modules of `scripts/release/sync_kernel/` are held to the limit, and it fails, naming the place, when a folder or module it is set to read is gone or gives no Python file.

## prerequisites

- 854 (makes `scripts/release/sync_kernel/`)
- 880, 891

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/checks/check_complexity.py`, as card 880 leaves it
- `scripts/checks/source_files.py`, as card 891 leaves it
- `tests/test_check_complexity.py`, as cards 602 and 851 leave it

## signal contract

### Emits

- none of the app's tags

### Consumes

- the files under `context_files`

### Invariants

- Every file the check read, it reads. No entry is added to the baseline.
- `run_ruff` takes no argument, and ruff gets the same options.

## artifact contract

### Files created

- none

### Files modified

- `scripts/checks/check_complexity.py`
- `tests/test_check_complexity.py`

### Edits

1. **`scripts/checks/check_complexity.py`**. Old:

```python
from baselines.entries import merged_keyed
```

New:

```python
from baselines.entries import merged_keyed
from source_files import require_files
```

After the list `MODULES`, a new line:

```python
FOLDERS = ("backend", "topologies", "command_line", "scripts")
```

The functions `python_files` and `checked_files`, whole. New:

```python
def python_files(folder: str) -> list[str]:
    return sorted(path.relative_to(ROOT).as_posix() for path in (ROOT / folder).rglob("*.py"))


def checked_files() -> list[str]:
    modules = {module: [module] if (ROOT / module).is_file() else [] for module in MODULES}
    found = modules | {folder: python_files(folder) for folder in FOLDERS}
    require_files("check_complexity", "Python", found)
    return [path for paths in found.values() for path in paths]
```

2. **`tests/test_check_complexity.py`**. The functions `test_run_ruff_passes_the_limit_and_the_modules_and_parses_the_json` and `test_run_ruff_passes_the_files_under_daemon_orchestration_and_command_line`, whole. Both ran ruff over a tree that lacked folders the check reads, and expected a pass. New, with a helper before them and two tests after:

```python
def _write_tree(repo: Path, *paths: str) -> None:
    for name in (*cc.MODULES, *paths):
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")


ONE_FILE_EACH = (
    "backend/server.py",
    "topologies/session.py",
    "command_line/chat.py",
    "scripts/checks/a_tool.py",
)


def test_run_ruff_passes_the_limit_and_the_modules_and_parses_the_json(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_tree(repo, *ONE_FILE_EACH)
    fake = _fake_run(0, '[{"code": "C901"}]')
    monkeypatch.setattr(subprocess, "run", fake)
    assert cc.run_ruff() == [{"code": "C901"}]
    command = fake.command  # type: ignore[attr-defined]
    assert command[command.index("--select") + 1] == "C901"
    assert command[command.index("--config") + 1] == "lint.mccabe.max-complexity = 10"
    assert "--exit-zero" in command
    files = command[command.index("--force-exclude") + 2 :]
    assert files == [*cc.MODULES, *ONE_FILE_EACH]
    assert fake.kwargs["cwd"] == repo  # type: ignore[attr-defined]


def test_run_ruff_passes_the_files_of_each_folder_in_order_and_at_any_depth(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = [
        "backend/applications/catalog.py",
        "backend/sessions/turn.py",
        "topologies/session/__init__.py",
        "topologies/session/turn_execution/queue.py",
        "command_line/chat.py",
        "scripts/checks/a_tool.py",
        "scripts/checks/b_tool.py",
        "scripts/release/sync_kernel/update.py",
    ]
    _write_tree(repo, *reversed(files))
    fake = _fake_run(0, "[]")
    monkeypatch.setattr(subprocess, "run", fake)
    cc.run_ruff()
    command = fake.command  # type: ignore[attr-defined]
    assert command[command.index("--force-exclude") + 2 :] == [*cc.MODULES, *files]


@pytest.mark.parametrize("folder", cc.FOLDERS)
def test_a_folder_that_gives_no_python_fails_by_its_name(repo: Path, folder: str) -> None:
    _write_tree(repo, *(path for path in ONE_FILE_EACH if not path.startswith(f"{folder}/")))
    with pytest.raises(SystemExit) as raised:
        cc.run_ruff()
    assert str(raised.value) == f"check_complexity: {folder} gives no Python file to read"


def test_a_module_that_is_gone_fails_by_its_name(repo: Path) -> None:
    _write_tree(repo, *ONE_FILE_EACH)
    (repo / "server.py").unlink()
    with pytest.raises(SystemExit) as raised:
        cc.run_ruff()
    assert str(raised.value) == "check_complexity: server.py gives no Python file to read"
```

3. The format:

```
uv run --project . ruff format scripts/checks/check_complexity.py tests/test_check_complexity.py
```

### Content assertions

- Ruff is given every file it was given, and the rest of the scripts:

```
PYTHONPATH=scripts/checks uv run --project . python -c '
from pathlib import Path
import check_complexity
checked = check_complexity.checked_files()
scripts = {path.as_posix() for path in Path("scripts").rglob("*.py")}
assert scripts <= set(checked) and len(checked) == len(set(checked))
assert "scripts/release/sync_kernel/update.py" in checked
assert {path.as_posix() for path in Path("scripts").glob("*/*.py")} <= scripts
'
```

- `git diff --exit-code -- scripts/checks/complexity_baseline.json`

### Command exit codes

- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . ruff check scripts/checks tests/test_check_complexity.py` returns 0
- `uv run --project . ruff format --check scripts/checks tests/test_check_complexity.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/checks/check_complexity.py tests/test_check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_check_complexity.py tests/test_fold_entries.py -q -p no:cacheprovider` returns 0

## observation contract

Each folder in turn is left out of a small tree, and the check ends by naming it.

## rules

- 12: existing part used: `require_files`.
- 16: the folders are a list of their own, which the test reads.

## done criteria

The check passes over every script at any depth, and fails by name for a folder that gives none.

## notes

The check becomes stricter by the form's word and the supervisor's: it reads `scripts/checks/baselines/entries.py` and the ten modules of `scripts/release/sync_kernel/` besides. No function in the text of cards 854 to 857 is over the limit. If one is over it when the card is built, the builder stops; no entry is added for new code.

No test goes. Two are written again: they expected a pass where folders were missing, and the form now asks for a failure there. Every assertion they made about the command and the order of the files stands.

ruff passes over a module that is gone with a warning alone, so the modules at the root are asked for like the folders.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file and its test, one concept: what the check reads.
