---
id: 891
status: pending
phase: 5
pass_kind: functional
---

# Sprint 891 — a repository that gives no file fails its checks

*Committed in substrate-ui.*

## scope

`source_files.py` gains `require_files`, which ends a check with a message that names each place it was set to read and found no file in. `source_files()` uses it, so `check_file_size.py`, `check_names.py` and `check_private_imports.py` fail when either repository is gone or gives no file of the kind they read. Cards 892 to 894 bring the other Python checks to it.

## prerequisites

- 851, 878, 879

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, the last sentence of "What a move takes with it"
- `scripts/checks/source_files.py`
- `scripts/checks/check_private_imports.py`, as card 878 leaves it
- `tests/test_check_baseline_gates.py`

## signal contract

### Emits

- none of the app's tags

### Consumes

- the files under `context_files`

### Invariants

- With both repositories in place, the three checks print and return what they did, and `source_files()` lists the same files in the same order.
- No check is given the staged files alone: each hook of these checks sets `pass_filenames: false`. A commit that touches none of their files passes as before.

## artifact contract

### Files created

- none

### Files modified

- `scripts/checks/source_files.py`
- `scripts/checks/check_private_imports.py`, one line
- `tests/test_check_baseline_gates.py`

### Edits

1. **`scripts/checks/source_files.py`**, the imports. Old:

```python
import subprocess
import sys
from pathlib import Path
```

New:

```python
import subprocess
import sys
from collections.abc import Collection, Mapping
from pathlib import Path
```

The function `source_files`, whole, with three before it. New:

```python
def require_files(check: str, kind: str, found: Mapping[str, Collection[object]]) -> None:
    empty = [place for place, files in found.items() if not files]
    if empty:
        sys.exit("\n".join(f"{check}: {place} gives no {kind} file to read" for place in empty))


def tracked(root: Path, patterns: tuple[str, ...]) -> list[str]:
    if not root.is_dir():
        return []
    listing = subprocess.run(
        ["git", "ls-files", *patterns], cwd=root, capture_output=True, text=True, check=True
    )
    return listing.stdout.splitlines()


def repository_files(name: str, patterns: tuple[str, ...]) -> list[Path]:
    listed = tracked(REPOSITORIES[name], patterns)
    paths = [Path(name) / relative for relative in listed if not skipped(relative)]
    return [path for path in paths if absolute(path).is_file()]


def source_files(patterns: tuple[str, ...] = PATTERNS) -> list[Path]:
    found = {name: repository_files(name, patterns) for name in REPOSITORIES}
    require_files("source_files", " ".join(patterns), found)
    return sorted(path for paths in found.values() for path in paths)
```

2. **`scripts/checks/check_private_imports.py`**, in `main`. Old:

```python
    found = {path.as_posix(): findings(path) for path in source_files() if path.suffix == ".py"}
```

New:

```python
    found = {path.as_posix(): findings(path) for path in source_files(("*.py",))}
```

3. **`tests/test_check_baseline_gates.py`**. Eight tests gave a check an empty repository of substrate and expected its usual verdict. They give it one clean file, and so does the one that gave it TypeScript alone:

```
perl -pi -e 's/write_tracked\(repositories\["substrate"\], \{\}\)/write_tracked(repositories["substrate"], {"k.py": CLEAN})/; s/write_tracked\(repositories\["substrate"\], \{"w\.ts": "export \{\};\\n"\}\)/write_tracked(repositories["substrate"], {"k.py": CLEAN})/' tests/test_check_baseline_gates.py
```

At the end of the file, three new tests:

```python
@pytest.mark.parametrize("module", [check_file_size, check_names, check_private_imports])
def test_a_repository_with_no_source_file_fails(repositories, module) -> None:
    write_tracked(repositories["substrate-ui"], {"m.py": CLEAN})
    write_tracked(repositories["substrate"], {"notes.md": "text\n"})
    with pytest.raises(SystemExit, match="substrate gives no .* file to read"):
        module.main([])


@pytest.mark.parametrize("module", [check_file_size, check_names, check_private_imports])
def test_a_repository_that_is_gone_fails(repositories, module) -> None:
    write_tracked(repositories["substrate-ui"], {"m.py": CLEAN})
    with pytest.raises(SystemExit, match="substrate gives no .* file to read"):
        module.main([])


def test_private_imports_fails_a_repository_with_no_python(repositories) -> None:
    write_tracked(repositories["substrate-ui"], {"m.py": CLEAN})
    write_tracked(repositories["substrate"], {"w.ts": "export {};\n"})
    with pytest.raises(SystemExit, match=r"substrate gives no \*\.py file to read"):
        check_private_imports.main([])
```

4. The format:

```
uv run --project . ruff format scripts/checks/source_files.py scripts/checks/check_private_imports.py tests/test_check_baseline_gates.py
```

### Content assertions

- The list of files is the one it was: `bash -c 'set -eu; kept=$(mktemp -d); trap "rm -f scripts/checks/before.py" EXIT; git show HEAD:scripts/checks/source_files.py > scripts/checks/before.py; uv run --project . python scripts/checks/before.py > "$kept/old"; uv run --project . python scripts/checks/source_files.py > "$kept/new"; test -s "$kept/old"; cmp "$kept/old" "$kept/new"'`
- `sh -c 'test "$(git diff -U0 -- tests/test_check_baseline_gates.py | grep -cE "^-[^-]")" -eq 9'`

### Command exit codes

- `uv run --project . ruff check scripts/checks tests/test_check_baseline_gates.py` returns 0
- `uv run --project . ruff format --check scripts/checks tests/test_check_baseline_gates.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/checks/source_files.py scripts/checks/check_private_imports.py tests/test_check_baseline_gates.py` returns 0
- `bash -c 'set +e; out=$(uv run --project . python scripts/checks/check_file_size.py); code=$?; set -e; test "$code" -eq 1; test "$out" = "substrate/research/scripts/assay_swebench_confirmatory.py: 517 lines at 100 columns, over 500"'` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_check_baseline_gates.py tests/test_fold_entries.py -q -p no:cacheprovider` returns 0

## observation contract

The three new tests take a repository away, empty it, and leave it without Python; each check then ends with a message that names it, and exit code 1.

## rules

- 11 and 12: what an empty place means is written once, beside the list of files the checks share.
- 19: a place that gives nothing is named at once, and not found out by a move that went unseen.

## done criteria

No check that lists both repositories passes on an empty one.

## notes

The form: "A check that finds none of its files fails, so that a move cannot leave one reading nothing."

No test goes. Nine lines change what they set up, because an empty repository now has a meaning of its own; each test still asks what it asked.

`sys.exit` with a text prints it on standard error and ends with 1, as the checks already do when ruff or vulture fails.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files and their test, one concept.
