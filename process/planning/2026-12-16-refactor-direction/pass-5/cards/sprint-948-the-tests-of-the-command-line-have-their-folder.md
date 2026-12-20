---
id: 948
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 948 — the tests of the command line have their folder

*Committed in substrate-ui.*

## scope

`tests/orchestration/command_line/`, 14 files, becomes `tests/command_line/`. Every file keeps its name. Two tests count their way to the root of the repository with one folder less.

## prerequisites

- 941, 942, 943
- 434 (adds `test_builder.py`), 435–440 (leave these tests as this card takes them)

## context_files

- `../standards/python-form.md`, rules 7 and 10
- `../sdd-kit-3/AGENTS.md`
- `tests/orchestration/command_line/test_chat_last_reply.py` and `test_verbs_listed.py`, `REPOSITORY`
- `tests/orchestration/command_line/served_daemon.py`, `session_records.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name, and each keeps its limit: `command_line` is in `LIMITED_FOLDERS`.
- `served_daemon` and `session_records` are imported by their bare names, as before. pytest puts the folder of a test on the path.
- History does not change: the list is in card 941.

## artifact contract

### Files created

- `tests/command_line/`, by `git mv`

### Files modified

- by commands: `test_chat_last_reply.py`, `test_verbs_listed.py`, `scripts/checks/baselines/names.json`, and what else names the folder

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything moves:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-948.txt"
test -s "${TMPDIR:-/tmp}/tests-before-948.txt"
```

2. The move:

```
find tests -name __pycache__ -type d -prune -exec rm -r {} +
git mv tests/orchestration/command_line tests/command_line
```

3. What names the folder:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json')
git grep -Ilz 'tests/orchestration/command_line' -- "${LIVE[@]}" | xargs -0 perl -pi -e 'next if /^\| 20\d\d-/; s{tests/orchestration/command_line\b}{tests/command_line}g'
```

4. The root of the repository:

```
perl -pi -e 's{Path\(__file__\)\.resolve\(\)\.parents\[3\]}{Path(__file__).resolve().parents[2]}' tests/command_line/test_chat_last_reply.py tests/command_line/test_verbs_listed.py
```

5. The format of what changed, and the new files known to git:

```
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project . ruff format
git add -A tests
```

### Content assertions

- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-948.txt" -'
```

- Every one of them has its limit:

```
uv run --project . python - tests/command_line <<'PY'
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

- `test "$(git ls-files 'tests/command_line/*.py' | wc -l)" -eq 14 && test -z "$(git ls-files tests/orchestration/command_line)"`
- `sh -c '! grep -n "parents\[3\]" tests/command_line/*.py'`
- `sh -c '! git grep -n "tests/orchestration/command_line" -- scripts harness WORKING_AGREEMENT.md | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'`

### Command exit codes

- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python -m pytest tests/command_line -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_chat_last_reply.py` and `test_verbs_listed.py` start the commands from the root of the repository.

## rules

- 7: a helper that one folder of tests uses stays in that folder.
- 10: the form gives the command line its own folder of tests.

## done criteria

The tests of `command_line/` stand in `tests/command_line/`.

## notes

`tests/command_line/` and `command_line/` do not hide each other. The package has an `__init__.py` and the folder of tests has none, so `import command_line` finds the package in either order of the path. The deck names the probe.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One folder moved, with what names it: one concept.
