---
id: 947
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 947 — the tests of the services and the applications have their folders

*Committed in substrate-ui.*

## scope

The nine files that test `backend/application_services/` go to `tests/backend/application_services/`: six from the top of `tests/`, three from `tests/orchestration/`. The four that test `backend/applications/` go to `tests/backend/applications/`. The three from `tests/orchestration/` carry a mark that keeps their limit of 30 seconds.

## prerequisites

- 941, 942, 943
- 608 (leaves the README as step 3 quotes it)
- 613, 617–619 (leave the three files as step 5 takes them)

## context_files

- `../standards/python-form.md`, rule 10
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-layout.md`, "The map" and "The limit of 30 seconds"
- `tests/conftest.py`, `LIMITED_FOLDERS`
- `tests/test_quit_clocks_519.py`, `MAIN_TS`
- `tests/orchestration/stopping/test_program_stop.py`, `tests/orchestration/stopping/test_work_refused_while_stopping.py`, `tests/orchestration/session/test_session_owners.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name.
- Every moved test that had the limit of 30 seconds has it. The six that had none have none: they wait up to 90 seconds for a server to end.
- Every file name is unique in `tests/`.
- History does not change: the list is in card 941.

## artifact contract

### Files created

- `tests/backend/application_services/`, nine files; `tests/backend/applications/`, four; by `git mv`

### Files modified

- by hand: `test_program_stop.py`, `test_work_refused_while_stopping.py`, `test_program_owners.py`, one line of `backend/applications/README.md`
- by commands: `test_quit_clocks.py`, `scripts/checks/baselines/names.json`, `WORKING_AGREEMENT.md`

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything moves:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-947.txt"
test -s "${TMPDIR:-/tmp}/tests-before-947.txt"
```

2. The moves:

```
mkdir -p tests/backend/application_services tests/backend/applications
git mv tests/test_quit_clocks_519.py tests/backend/application_services/test_quit_clocks.py
git mv tests/test_quit_queued_turn_699.py tests/backend/application_services/test_quit_queued_turn.py
git mv tests/test_shutdown_interrupts_running_turn_101.py tests/backend/application_services/test_shutdown_interrupts_running_turn.py
git mv tests/test_quit_stops_runs.py tests/test_server_daemon_shutdown.py tests/test_server_shutdown_skips_fresh_sessions.py tests/orchestration/stopping/test_program_stop.py tests/orchestration/stopping/test_work_refused_while_stopping.py tests/backend/application_services/
git mv tests/orchestration/session/test_session_owners.py tests/backend/application_services/test_program_owners.py
git mv tests/orchestration/applications/test_application_manifests.py tests/orchestration/applications/test_builders.py tests/orchestration/applications/test_one_shot_runs_report.py tests/orchestration/applications/test_shipped_manifests.py tests/backend/applications/
find tests -name __pycache__ -type d -prune -exec rm -r {} +
find tests -type d -empty -delete
```

3. What names a moved file by its path, or by a file name that changed:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json')
export MOVED=$(mktemp)
git diff --cached -M100% --diff-filter=R --name-status -- tests | cut -f2,3 > "$MOVED"
test "$(wc -l < "$MOVED")" -eq 13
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

**`backend/applications/README.md`**, as card 608 leaves it, names the folder and no file, so the command passes over it. Under "Tests". Old:

```
`tests/orchestration/applications/` builds each of the three topologies
```

New:

```
`tests/backend/applications/` builds each of the three topologies
```

4. The root of the repository, for the module of main that the test reads:

```
perl -pi -e 's{Path\(__file__\)\.resolve\(\)\.parent\.parent}{Path(__file__).resolve().parents[3]}' tests/backend/application_services/test_quit_clocks.py
```

5. The limit the three files had from their old folder.

**`tests/backend/application_services/test_program_stop.py`**, directly after the imports and before `class Language:`, and **`test_work_refused_while_stopping.py`**, directly after the imports and before `SESSION_ID`. Both import pytest. New in each:

```python
pytestmark = pytest.mark.timeout(30)
```

**`tests/backend/application_services/test_program_owners.py`**. It does not import pytest. Directly after `from unittest.mock import patch`:

```python

import pytest
```

and directly after its last import, `from topologies.session.events import UserMessage`:

```python

pytestmark = pytest.mark.timeout(30)
```

6. The format of what changed, and the new files known to git:

```
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project . ruff format
git add -A tests
```

### Content assertions

- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-947.txt" -'
```

- Every moved test that had the limit has one:

```
uv run --project . python - tests/backend/applications tests/backend/application_services/test_program_stop.py tests/backend/application_services/test_work_refused_while_stopping.py tests/backend/application_services/test_program_owners.py <<'PY'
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

- `test "$(git ls-files 'tests/backend/application_services/*.py' | wc -l)" -eq 9 && test "$(git ls-files 'tests/backend/applications/*.py' | wc -l)" -eq 4`
- `test "$(git ls-files tests/orchestration/applications tests/orchestration/stopping | tr '\n' ' ')" = "tests/orchestration/applications/test_golden_master.py tests/orchestration/stopping/test_runs_in_their_windows.py "`
- The README names the folder where it is: `grep -qF '`tests/backend/applications/` builds' backend/applications/README.md && test -z "$(grep 'tests/orchestration' backend/applications/README.md)"`
- `grep -qF 'Path(__file__).resolve().parents[3] / "src" / "main"' tests/backend/application_services/test_quit_clocks.py`
- `sh -c '! git grep -nE "tests/(test_(quit_|shutdown_|server_)|orchestration/applications/test_(app|bui|one|shi))" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)captures" ":(exclude)handoffs" ":(exclude)harness/fixtures" ":(exclude)src/renderer/vocabulary/signals" ":(exclude)BLACKBOARD.md" ":(exclude)KIT_DIARY.md" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'`
- `test -z "$(git ls-files 'tests/*.py' | xargs -n1 basename | grep -v '^conftest\.py$' | sort | uniq -d | grep -v '^test_catalog\.py$')"`

### Command exit codes

- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python scripts/checks/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/backend/application_services tests/backend/applications -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_quit_stops_runs.py` starts and ends a real server four times.

## rules

- 10: test folders mirror the package, and a file is named for the behavior it tests.

## done criteria

Every test of the program's owners, of its stop and of its applications stands in the folder of the module it checks.

## notes

`test_session_owners.py` tests `ProgramOwners` of `owners.py`. It has the name of that.

`test_golden_master.py` stays until card 955: it compares the records of the session topology, not an application. `test_runs_in_their_windows.py` goes with the runs in card 952.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Files moved to the folders of what they test: one concept.
