---
id: 894
status: pending
phase: 5
pass_kind: functional
---

# Sprint 894 — the gate index and the server's names fail on an empty folder

*Committed in substrate-ui.*

## scope

`check_gate_index.py` fails, naming `harness`, when git tracks no TypeScript there, and `check_server_refs.py` fails, naming `backend`, when git tracks no Python there.

## prerequisites

- 883, 891

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/checks/check_gate_index.py`, `scripts/checks/check_server_refs.py`, as card 883 leaves them
- `scripts/checks/source_files.py`, as card 891 leaves it
- `tests/test_check_server_refs.py`, `tests/_gate_repositories.py`

## signal contract

### Emits

- none of the app's tags

### Consumes

- the files under `context_files`

### Invariants

- With both folders in place the checks print and return what they did.
- `check_server_refs.py` still passes a tree that has no `server.py`.

## artifact contract

### Files created

- `tests/scripts/test_check_gate_index.py`

### Files modified

- `scripts/checks/check_gate_index.py`
- `scripts/checks/check_server_refs.py`
- `tests/test_check_server_refs.py`

### Edits

1. **`scripts/checks/check_gate_index.py`**, after `from pathlib import Path`:

```python

from source_files import require_files
```

In `main`. Old:

```python
    files = tracked_files()
    entries
```

New:

```python
    files = tracked_files()
    gates = [path for path in files if path.endswith(".ts")]
    require_files("check_gate_index", "TypeScript", {"harness": gates})
    entries
```

2. **`scripts/checks/check_server_refs.py`**, after `from pathlib import Path`:

```python

from source_files import require_files
```

In `names_moved_to_the_backend`. Old:

```python
    modules = [path for path in paths if path.startswith("backend/") and path.endswith(".py")]
```

New:

```python
    modules = [path for path in paths if path.startswith("backend/") and path.endswith(".py")]
    require_files("check_server_refs", "Python", {"backend": modules})
```

3. **`tests/test_check_server_refs.py`**, at its end:

```python


def test_a_tree_whose_backend_is_gone_fails_by_its_name(tmp_path: Path) -> None:
    build_tree(tmp_path, "nothing beside it")
    subprocess.run(["git", "-C", str(tmp_path), "rm", "-rqf", "backend"], check=True)
    result = run(tmp_path)
    assert result.returncode == 1
    assert result.stderr.strip() == "check_server_refs: backend gives no Python file to read"
```

4. **`tests/scripts/test_check_gate_index.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The check of the gate index: a gate without an entry, an entry without a file, and no gates."""

from __future__ import annotations

from pathlib import Path

import check_gate_index
import pytest
from _gate_repositories import write_tracked

GATE = "async function main(): Promise<void> {}\n"
INDEX = '  {\n    path: "harness/shakeout/listed.ts",\n  },\n'


@pytest.fixture
def repository(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_an_index_that_names_every_gate_passes(
    repository: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_tracked(
        repository,
        {
            "package.json": '{"scripts": {}}',
            "harness/gate_index.ts": INDEX,
            "harness/shakeout/listed.ts": GATE,
        },
    )
    assert check_gate_index.main() == 0
    assert capsys.readouterr().out == (
        "1 entries, 0 files without an entry, 0 entries without a file\n"
    )


def test_a_gate_without_an_entry_and_an_entry_without_a_file_fail(
    repository: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_tracked(
        repository,
        {
            "package.json": '{"scripts": {}}',
            "harness/gate_index.ts": INDEX,
            "harness/shakeout/new_gate.ts": GATE,
        },
    )
    assert check_gate_index.main() == 1
    assert capsys.readouterr().out.splitlines()[:2] == [
        "no entry: harness/shakeout/new_gate.ts",
        "no file: harness/shakeout/listed.ts",
    ]


def test_a_harness_with_no_typescript_fails_by_its_name(repository: Path) -> None:
    write_tracked(repository, {"package.json": '{"scripts": {}}', "harness/notes.md": "text\n"})
    with pytest.raises(SystemExit) as raised:
        check_gate_index.main()
    assert str(raised.value) == "check_gate_index: harness gives no TypeScript file to read"
```

5. The format:

```
uv run --project . ruff format scripts/checks/check_gate_index.py scripts/checks/check_server_refs.py tests/test_check_server_refs.py tests/scripts/test_check_gate_index.py
git add tests/scripts/test_check_gate_index.py
```

### Content assertions

- `grep -q 'require_files("check_gate_index"' scripts/checks/check_gate_index.py`
- `grep -q 'require_files("check_server_refs"' scripts/checks/check_server_refs.py`

### Command exit codes

- `uv run --project . python scripts/checks/check_gate_index.py` returns 0
- `uv run --project . python scripts/checks/check_server_refs.py` returns 0
- `uv run --project . ruff check scripts/checks tests/test_check_server_refs.py tests/scripts` returns 0
- `uv run --project . ruff format --check scripts/checks tests/test_check_server_refs.py tests/scripts` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/checks/check_gate_index.py scripts/checks/check_server_refs.py tests/test_check_server_refs.py tests/scripts/test_check_gate_index.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_check_server_refs.py tests/scripts/test_check_gate_index.py -q -p no:cacheprovider` returns 0

## observation contract

Each check runs in a small repository whose folder is gone or empty, and ends by naming it.

## rules

- 10 and 21: the check of the gate index had no test; its three behaviors have one each, in the folder the form gives the tests of scripts.
- 12: existing part used: `require_files`.

## done criteria

Both checks fail by name when their folder gives nothing.

## notes

The index itself is a TypeScript file of `harness/`, so the check fails by name before it tries to read it.

`app-tests-daemon` moves the other tests of the checks to `tests/scripts/`, beside the new one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files and their tests, one concept.
