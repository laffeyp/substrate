---
id: 893
status: pending
phase: 5
pass_kind: functional
---

# Sprint 893 — the dead-code check fails on an empty folder

*Committed in substrate-ui.*

## scope

`check_dead_code.py` fails, naming the folder, when a folder that knip or vulture is set to read is gone or gives no file of the kind that tool reads.

## prerequisites

- 691, 821 (leave `src/` and `harness/` as knip's project)
- 881, 891

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/checks/check_dead_code.py`, as card 881 leaves it
- `scripts/checks/source_files.py`, as card 891 leaves it
- `knip.jsonc`, `project`
- `tests/test_check_dead_code.py`, as cards 602, 851 and 852 leave it

## signal contract

### Emits

- none of the app's tags

### Consumes

- the files under `context_files`

### Invariants

- knip and vulture get the commands they get, word for word.
- With every folder in place the check prints and returns what it did.

## artifact contract

### Files created

- none

### Files modified

- `scripts/checks/check_dead_code.py`
- `tests/test_check_dead_code.py`

### Edits

1. **`scripts/checks/check_dead_code.py`**. Old:

```python
from baselines.entries import merged_keyed
```

New:

```python
from baselines.entries import merged_keyed
from source_files import require_files
```

The list `VULTURE`, whole, with two lines before it. New:

```python
KNIP_FOLDERS = ("src", "harness")
VULTURE_FOLDERS = ("backend", "topologies", "command_line", "scripts")
VULTURE = [
    "uvx",
    "vulture@2.16",
    "--min-confidence",
    "60",
    "server.py",
    *VULTURE_FOLDERS,
    "vulture_whitelist.py",
]
```

Directly before `def _run`, a new function:

```python
def _require(kind: str, suffixes: tuple[str, ...], folders: tuple[str, ...]) -> None:
    found = {
        folder: [path for path in (ROOT / folder).rglob("*") if path.suffix in suffixes]
        for folder in folders
    }
    require_files("check_dead_code", kind, found)
```

In `knip_findings`. Old:

```python
    report = json.loads(_run(KNIP, "knip", {0}))
```

New:

```python
    _require("TypeScript", (".ts", ".tsx"), KNIP_FOLDERS)
    report = json.loads(_run(KNIP, "knip", {0}))
```

In `vulture_findings`. Old:

```python
def vulture_findings() -> dict[Key, int]:
    return dict(
```

New:

```python
def vulture_findings() -> dict[Key, int]:
    _require("Python", (".py",), VULTURE_FOLDERS)
    return dict(
```

2. **`tests/test_check_dead_code.py`**, in the fixture `repo`, directly before its `return tmp_path`:

```python
    for folder in (*cdc.KNIP_FOLDERS, *cdc.VULTURE_FOLDERS):
        (tmp_path / folder).mkdir(exist_ok=True)
        suffix = "ts" if folder in cdc.KNIP_FOLDERS else "py"
        (tmp_path / folder / f"probe.{suffix}").write_text("", encoding="utf-8")
```

At the end of the file, two new tests:

```python
@pytest.mark.parametrize("folder", cdc.VULTURE_FOLDERS)
def test_a_folder_that_gives_vulture_no_python_fails_by_its_name(repo: Path, folder: str) -> None:
    (repo / folder / "probe.py").unlink()
    with pytest.raises(SystemExit) as raised:
        cdc.vulture_findings()
    assert str(raised.value) == f"check_dead_code: {folder} gives no Python file to read"


@pytest.mark.parametrize("folder", cdc.KNIP_FOLDERS)
def test_a_folder_that_gives_knip_no_typescript_fails_by_its_name(repo: Path, folder: str) -> None:
    (repo / folder / "probe.ts").unlink()
    (repo / folder).rmdir()
    with pytest.raises(SystemExit) as raised:
        cdc.knip_findings()
    assert str(raised.value) == f"check_dead_code: {folder} gives no TypeScript file to read"
```

3. The format:

```
uv run --project . ruff format scripts/checks/check_dead_code.py tests/test_check_dead_code.py
```

### Content assertions

- The command to vulture is the one it was, and knip's project names the folders asked for:

```
bash -c '
set -eu
trap "rm -f scripts/checks/before.py" EXIT
git show HEAD:scripts/checks/check_dead_code.py > scripts/checks/before.py
PYTHONPATH=scripts/checks uv run --project . python -c "
import re
from pathlib import Path
import before, check_dead_code
assert before.VULTURE == check_dead_code.VULTURE and before.KNIP == check_dead_code.KNIP
project = re.search(r\"\\\"project\\\": \\[([^\\]]*)\\]\", Path(\"knip.jsonc\").read_text())[1]
assert {name.split(\"/\")[0] for name in re.findall(r\"\\\"([^\\\"]+)\\\"\", project)} == set(check_dead_code.KNIP_FOLDERS), project
"
'
```

### Command exit codes

- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . ruff check scripts/checks tests/test_check_dead_code.py` returns 0
- `uv run --project . ruff format --check scripts/checks tests/test_check_dead_code.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/checks/check_dead_code.py tests/test_check_dead_code.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python -m pytest tests/test_check_dead_code.py tests/test_fold_entries.py -q -p no:cacheprovider` returns 0

## observation contract

Each folder in turn is emptied or taken away in a small tree, and the check ends by naming it before it starts a tool.

## rules

- 12: existing part used: `require_files`.
- 16: the folders vulture reads stand once, and its command is built from them.

## done criteria

The check fails by name for each of the six folders that gives nothing.

## notes

vulture refuses a path that is gone, and passes an empty one. knip passes both.

No test goes. The fixture makes the folders the check reads, because some tests run the two tools' readers in it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file and its test, one concept.
