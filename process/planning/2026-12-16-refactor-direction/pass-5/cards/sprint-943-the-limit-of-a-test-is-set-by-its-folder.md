---
id: 943
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 943 — the limit of a test is set by its folder

*Committed in substrate-ui.*

## scope

`tests/orchestration/conftest.py` does two things: it gives every test beside it 30 seconds, and it holds the fixture `no_escape_guard`. The limit moves to `tests/conftest.py`, which names the folders that have it, so that a test keeps its limit when it moves. The fixture moves to `tests/topologies/session/conftest.py` with the five tests that ask for it. The tests of `support/` and of `fixtures/` move beside what they check.

## prerequisites

- 941, 942

## context_files

- `../standards/python-form.md`, rules 10 and 12
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-layout.md`, "The map" and "The limit of 30 seconds"
- `tests/conftest.py`, `tests/orchestration/conftest.py`
- `WORKING_AGREEMENT.md`, the row of the escape guard

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name.
- Every test that had the limit has it. A test with a `timeout` mark of its own keeps that one.
- No test outside the named folders gets a limit by this card.
- The five tests with a live model still run under the escape guard.
- History does not change: the list is in card 941.

## artifact contract

### Files created

- `tests/topologies/session/conftest.py`, by `git mv` from `tests/orchestration/conftest.py`
- `tests/topologies/session/`, four tests; `tests/topologies/session/session_tools/`, one
- `tests/support/test_no_escape_guard.py`, `tests/fixtures/test_ci_topology_empty_turns.py`, `tests/fixtures/test_scripted_session_declaration.py`

### Files modified

- by hand: `tests/conftest.py`, `tests/topologies/session/conftest.py`, `WORKING_AGREEMENT.md`
- by a command: `scripts/checks/baselines/names.json` and what else names a moved file

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything moves:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-943.txt"
test -s "${TMPDIR:-/tmp}/tests-before-943.txt"
```

2. The moves:

```
mkdir -p tests/topologies/session/session_tools
git mv tests/orchestration/conftest.py tests/topologies/session/conftest.py
git mv tests/orchestration/session/test_sandboxed_tool_execution_real_model.py tests/orchestration/session/test_sandboxed_tool_network_real_model.py tests/orchestration/session/test_sandboxed_tool_read_real_model.py tests/orchestration/session/test_sandboxed_tool_write_real_model.py tests/topologies/session/
git mv tests/orchestration/session/test_sandboxed_tool_spawn_real_model.py tests/topologies/session/session_tools/
git mv tests/orchestration/test_no_escape_guard.py tests/support/
git mv tests/orchestration/fixtures/test_defect_ci_topology_empty_turns.py tests/fixtures/test_ci_topology_empty_turns.py
git mv tests/orchestration/session/test_scripted_session_declaration.py tests/fixtures/
find tests -name __pycache__ -type d -prune -exec rm -r {} +
find tests -type d -empty -delete
```

3. What names a moved file by its path, or by a file name that changed:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json')
export MOVED=$(mktemp)
git diff --cached -M100% --diff-filter=R --name-status -- tests | cut -f2,3 > "$MOVED"
test "$(wc -l < "$MOVED")" -eq 9
git grep -Ilz 'test' -- "${LIVE[@]}" | xargs -0 perl -pi -e '
  BEGIN {
    open my $list, "<", $ENV{MOVED} or die;
    while (<$list>) {
      chomp; my ($old, $new) = split /\t/; $path{$old} = $new;
      s{.*/}{} for $old, $new; $file{$old} = $new if $old ne $new;
    }
    ($paths, $files) = map { join "|", map { quotemeta } sort { length $b <=> length $a } keys %$_ } \%path, \%file;
  }
  next if /^\| 20\d\d-/;
  s{(?<![\w./-])((?:substrate-ui/)?)($paths)(?![\w/])}{$1$path{$2}}g;
  s{(?<![\w./-])($files)(?![\w/])}{$file{$1}}g if $files;
'
```

4. **`tests/topologies/session/conftest.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The escape guard a tool test with a live model opts into."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from support.escape_guard import real_user_home, watched_folders, watching


@pytest.fixture
def no_escape_guard() -> Iterator[None]:
    with watching(watched_folders([real_user_home(), Path.home()])):
        yield
```

5. **`tests/conftest.py`**. Old:

```python
os.environ["SUBSTRATE_BOOT_ID"] = "pytest"
```

New:

```python
os.environ["SUBSTRATE_BOOT_ID"] = "pytest"

LIMIT_SECONDS = 30
LIMITED_FOLDERS = tuple(
    Path(__file__).parent / folder
    for folder in (
        "backend/applications",
        "command_line",
        "fixtures",
        "orchestration",
        "support",
        "topologies",
    )
)


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        is_limited = any(item.path.is_relative_to(folder) for folder in LIMITED_FOLDERS)
        if is_limited and item.get_closest_marker("timeout") is None:
            item.add_marker(pytest.mark.timeout(LIMIT_SECONDS))
```

6. **`WORKING_AGREEMENT.md`**, the row of the escape guard, as step 3 leaves it. Old:

```
Also gives every test under `tests/orchestration/` the 30-second limit that substrate's tests run under, except a test that carries its own `timeout` mark; `pytest.ini` sets `asyncio_mode = auto`.
```

New:

```
`tests/conftest.py` gives every test of the folders in its `LIMITED_FOLDERS` the 30-second limit that substrate's tests run under, except a test that carries its own `timeout` mark; `pytest.ini` sets `asyncio_mode = auto`.
```

7. The format of what changed, and the new files known to git:

```
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project . ruff format
git add -A tests
```

### Content assertions

- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-943.txt" -'
```

- Every test that had the limit has one:

```
uv run --project . python - tests/orchestration tests/support tests/fixtures tests/topologies <<'PY'
import sys

import pytest


class Limits:
    def pytest_collection_finish(self, session):
        unlimited = [i.nodeid for i in session.items if i.get_closest_marker("timeout") is None]
        assert session.items and not unlimited, unlimited


options = ["--collect-only", "-q", "-p", "no:cacheprovider"]
raise SystemExit(pytest.main([*sys.argv[1:], *options], plugins=[Limits()]))
PY
```

- A test outside those folders has none but its own: the same program with `tests/test_server_session_create.py` in place of the four folders exits with a number that is not 0.
- `test ! -e tests/orchestration/conftest.py && test ! -e tests/orchestration/fixtures`
- `test "$(git grep -l 'usefixtures("no_escape_guard")' -- tests | grep -c '^tests/topologies/session/')" -eq 5`

### Command exit codes

- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python -m pytest tests/support tests/fixtures -q -p no:cacheprovider` returns 0
- `uv run --project . python -m pytest tests/topologies --setup-plan -q -p no:cacheprovider` returns 0; it finds the fixture of each of the five tests and runs none

## observation contract

None; the card changes no behavior of the app. The second assertion reads the mark of every test that had the limit.

## rules

- 10: a test stands in the folder of the module whose behavior it checks. `escape_guard.py` is in `tests/support/`, and `session_ci_topology.py` in `tests/fixtures/`.
- 12: one hook sets the limit. Without it, three folders would each need the same one.

## done criteria

A test's folder says whether it has the limit of 30 seconds, and one file names those folders.

## notes

Tests that leave `tests/orchestration/` for a folder that is not named take their limit with them: card 947 gives three files a mark, and `test_parked_session_resumes.py` has one.

`"orchestration"` stays in the list until the folder is gone. The deck says what is still in it after card 955.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One hook, and the files that stood under it: one concept.
