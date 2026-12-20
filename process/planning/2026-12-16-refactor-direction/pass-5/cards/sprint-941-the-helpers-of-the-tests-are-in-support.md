---
id: 941
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 941 — the helpers of the tests are in `tests/support/`

*Committed in substrate-ui.*

## scope

The nine modules `tests/_*.py` and the twelve of `tests/orchestration/support/` move into `tests/support/`. The nine lose the underscore. Every import of them follows, in the tests and in `harness/observation/`. No helper does anything else than before.

## prerequisites

- 381–900 (leave the tests, the scripts and the settings as this card takes them)
- 901–939 (change `harness/observation/` and one test, at the old names of the helpers)

## context_files

- `../standards/python-form.md`, rules 2, 7 and 10
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Tests"
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-layout.md`, "The map"
- `pytest.ini`, `tests/conftest.py`
- `tests/_damaged_record.py`, `tests/_language_stand_in.py`, `tests/_quit_daemon.py`, `tests/_quit_lock_holder.py`
- `harness/observation/observe.py`
- `scripts/checks/smallest_test_set.ts`, `PRODUCT_ROOTS`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name.
- **How the tests import.** pytest runs in its default mode, `prepend`: it puts the folder of each test file and of each `conftest.py` on the path, and a file without an `__init__.py` beside it is imported by its bare name. So the names of the test files are unique in the whole tree. No folder of `tests/` gets an `__init__.py`. `tests/` itself is on the path through `tests/conftest.py`, and `support` is found there.
- `harness/observation/observe.py` puts `tests/` on the path already, and keeps doing so.
- `BLACKBOARD.md`, `KIT_DIARY.md`, the rows of `WORKING_AGREEMENT.md` that open with a date, `process/`, `runs/`, `captures/`, `handoffs/`, `_deprecated/`, `harness/fixtures/`, the locked vocabulary and `gitleaks-baseline.json` do not change.

## artifact contract

### Files created

- `tests/support/`, 21 modules, by `git mv`

### Files modified

- every test and every module of `harness/observation/` that imports one of the nine, by a command
- `scripts/checks/baselines/names.json` and `WORKING_AGREEMENT.md`, by a command
- by hand: `tests/support/damaged_record.py`, `language_stand_in.py`, `quit_daemon.py`, `quit_lock_holder.py`; `scripts/checks/smallest_test_set.ts`

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything moves:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-941.txt"
test -s "${TMPDIR:-/tmp}/tests-before-941.txt"
```

2. The moves:

```
mkdir -p tests/support
git mv tests/_damaged_record.py tests/support/damaged_record.py
git mv tests/_file_routes.py tests/support/file_routes.py
git mv tests/_gate_repositories.py tests/support/gate_repositories.py
git mv tests/_language_stand_in.py tests/support/language_stand_in.py
git mv tests/_quit_daemon.py tests/support/quit_daemon.py
git mv tests/_quit_lock_holder.py tests/support/quit_lock_holder.py
git mv tests/_quit_stand_in_driver.py tests/support/quit_stand_in_driver.py
git mv tests/_reread.py tests/support/reread.py
git mv tests/_serving.py tests/support/serving.py
git mv tests/orchestration/support/ci_session.py tests/orchestration/support/escape_guard.py tests/orchestration/support/model_call_stubs.py tests/orchestration/support/record_frames.py tests/orchestration/support/registry_build.py tests/orchestration/support/sandbox.py tests/orchestration/support/session_build.py tests/orchestration/support/session_turns.py tests/orchestration/support/slow_predicate.py tests/orchestration/support/text.py tests/orchestration/support/tool_argument_calls.py tests/orchestration/support/turn_threads.py tests/support/
find tests -name __pycache__ -type d -prune -exec rm -r {} +
find tests -type d -empty -delete
```

3. What names a moved file by its path, or by a file name that changed:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json')
export MOVED=$(mktemp)
git diff --cached -M100% --diff-filter=R --name-status -- tests | cut -f2,3 > "$MOVED"
test "$(wc -l < "$MOVED")" -eq 21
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

In `quit_daemon.py` this also renames the two files it starts, `"quit_stand_in_driver.py"` and `"quit_lock_holder.py"`.

4. The imports, with the one that `language_stand_in.py` writes into a script, and one name in prose:

```
git grep -lzP '^\s*from _(damaged_record|file_routes|gate_repositories|language_stand_in|quit_daemon|reread|serving) import ' -- tests harness |
  xargs -0 perl -pi -e 's{^(\s*from )_(damaged_record|file_routes|gate_repositories|language_stand_in|quit_daemon|reread|serving)(?= import )}{$1support.$2}'
perl -pi -e 's{`_language_stand_in`}{`language_stand_in`}g' tests/test_session_language_single_flight.py
```

5. The root of the repository, one folder further up:

```
perl -pi -e 's{Path\(__file__\)\.resolve\(\)\.parent\.parent}{Path(__file__).resolve().parents[2]}' tests/support/language_stand_in.py tests/support/quit_daemon.py tests/support/quit_lock_holder.py
```

6. **`tests/support/damaged_record.py`**. The comment has been carried out: the form gives the tests the folders of the code, and cards 941 to 955 put them there (comment 27). These four lines go:

```python
# NOTE: What is the proper organization of tests in a Python project like this? This cannot be it.
# This is flat and insane. Normally I see test files normally mirroring the actual file structure of
# the repo, right? The test folder mirrors the structure of the other one except it's for tests,
# right? How are we supposed to do this in Python, the correct way?
```

7. **`scripts/checks/smallest_test_set.ts`**, in `PRODUCT_ROOTS`. This line goes; `"tests/support/",` above it stays:

```ts
  "tests/orchestration/support/",
```

8. **`WORKING_AGREEMENT.md`**, the row of the helpers. Old:

```
| The orchestration tests' session helpers:
```

New:

```
| The tests' session helpers:
```

9. The format of what changed, and the new files known to git:

```
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project . ruff format
git add -A tests
```

### Content assertions

- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-941.txt" -'
```

- `test "$(git ls-files 'tests/support/*.py' | wc -l)" -eq 21`
- `test -z "$(git ls-files 'tests/_*.py' tests/orchestration/support)"`
- No import names an old module, at the top of a file or inside a function: `sh -c '! git grep -nP "(from|import) _(damaged_record|file_routes|gate_repositories|language_stand_in|quit_daemon|quit_lock_holder|quit_stand_in_driver|reread|serving)\b" -- tests harness scripts'`
- `sh -c '! git grep -n "tests/orchestration/support\|tests/_[a-z]" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)captures" ":(exclude)handoffs" ":(exclude)harness/fixtures" ":(exclude)src/renderer/vocabulary/signals" ":(exclude)BLACKBOARD.md" ":(exclude)KIT_DIARY.md" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'`
- `sh -c '! grep -n "NOTE" tests/support/damaged_record.py'`

### Command exit codes

- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `uv run --project . ruff check tests harness` returns 0
- `uv run --project . ruff format --check tests harness` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python scripts/checks/check_server_refs.py` returns 0
- `npx prettier --check --log-level warn scripts/checks/smallest_test_set.ts` returns 0
- `npx tsc -p scripts` returns 0
- `uv run --project . python -m pytest tests/test_damage_inside_a_record.py tests/test_language_in_child_722.py tests/test_language_route_168.py tests/test_session_language_single_flight.py tests/test_quit_stops_runs.py tests/test_second_daemon_refused.py tests/test_observation_tool.py tests/test_store_compatibility.py tests/test_check_baseline_gates.py tests/scripts/test_check_gate_index.py tests/orchestration/test_no_escape_guard.py -q -p no:cacheprovider` returns 0
- `uv run --project . python harness/observation/observe.py --list` returns 0

## observation contract

None; the card changes no behavior. The collection imports every test, and so every helper a test takes at its top.

## rules

- 2: an underscore says that no caller outside the package imports the file. At `c8944615` a hundred files imported these.
- 7: `tests/support/` is the one folder for helpers that several folders of tests share, each module named for what it holds.

## done criteria

Every shared helper of the tests stands in `tests/support/`, and no module there is named as internal.

## notes

A change that commands make whole is one card (direction 25).

`from _language_stand_in import busy_work` stands in a text that `language_stand_in.py` writes out and runs in a child. The command changes it with the rest, and `test_language_in_child_722.py` runs the child.

`served_daemon.py` and `session_records.py` are used by the tests of the command line alone. They stay beside them (rule 7), and card 948 moves them.

The tests named in the last commands are those whose helper changed in more than its name.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One folder filled, with what names its files: one concept.
