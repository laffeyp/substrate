---
id: 954
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 954 — the tests of the turn, the views and the vocabulary have their folders

*Committed in substrate-ui.*

## scope

Four folders of `topologies/session/` get their folder of tests: `turn_execution/` with 13 files, `views/` with six, `producers/` with one and `session_vocabulary/` with four. Twenty-three come from `tests/orchestration/`, one from the top of `tests/`. Only paths change.

## prerequisites

- 941, 942, 943
- 950–953 (leave these files alone in their old folders)

## context_files

- `../standards/python-form.md`, rule 10
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-layout.md`, "The map", the four folders
- `tests/orchestration/session/test_session_views.py`, `test_turn_state_advance.py`, `test_trigger_names.py`, `tests/orchestration/language/test_language_vocabulary.py`, the lines with `__file__`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name, and each keeps its limit: `topologies` is in `LIMITED_FOLDERS`.
- No line of a test changes but one that names a test by its path, and the four that work out a place from the test's own.
- Every file name is unique in `tests/`.
- History does not change: the list is in card 941.

## artifact contract

### Files created

- the four folders under `tests/topologies/session/`, 24 files, by `git mv`

### Files modified

- by commands: four of the moved tests, `scripts/checks/smallest_test_set.ts`, `scripts/checks/baselines/names.json`, `WORKING_AGREEMENT.md`

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything moves:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-954.txt"
test -s "${TMPDIR:-/tmp}/tests-before-954.txt"
```

2. The moves:

```
mkdir -p tests/topologies/session/turn_execution tests/topologies/session/views tests/topologies/session/producers tests/topologies/session/session_vocabulary
git mv tests/orchestration/registry/test_lazy_turn_index.py tests/orchestration/registry/test_turn_lock_timeout.py tests/orchestration/session/test_run_sequence.py tests/orchestration/session/test_session_turn_numbering.py tests/orchestration/session/test_turn_failure_state.py tests/orchestration/turns/test_dispatcher.py tests/orchestration/turns/test_handles.py tests/orchestration/turns/test_queue.py tests/orchestration/turns/test_threads.py tests/orchestration/turns/test_turn_input.py tests/orchestration/turns/test_turn_moments.py tests/topologies/session/turn_execution/
git mv tests/orchestration/turns/test_defect_turn_predicate_budget.py tests/topologies/session/turn_execution/test_turn_predicate_budget.py
git mv tests/test_session_registry_first_turn_uses_run.py tests/topologies/session/turn_execution/test_first_turn_uses_run.py
git mv tests/orchestration/prompts/test_harness_prompt_measured.py tests/orchestration/prompts/test_turn_counted_once.py tests/orchestration/session/test_session_views.py tests/orchestration/session/test_turn_state_advance.py tests/topologies/session/views/
git mv tests/orchestration/session/test_defect_turn_state_view.py tests/topologies/session/views/test_turn_state_view.py
git mv tests/orchestration/bundles/test_bundle_style_stack.py tests/topologies/session/views/test_old_style_fragments.py
git mv tests/orchestration/session/test_defect_seed_warning_fraction.py tests/topologies/session/producers/test_seed_warning_fraction.py
git mv tests/orchestration/language/test_language_vocabulary.py tests/orchestration/session/test_session_vocabulary_constants.py tests/orchestration/session/test_trigger_names.py tests/orchestration/session_runs/test_run_vocabulary.py tests/topologies/session/session_vocabulary/
find tests -name __pycache__ -type d -prune -exec rm -r {} +
find tests -type d -empty -delete
```

3. What names a moved file by its path, or by a file name that changed:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json')
export MOVED=$(mktemp)
git diff --cached -M100% --diff-filter=R --name-status -- tests | cut -f2,3 > "$MOVED"
test "$(wc -l < "$MOVED")" -eq 24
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

4. The places a test works out from its own. `tests/` is three folders up now, and the root four:

```
perl -pi -e 's{(Path\(__file__\)\.resolve\(\))\.parents\[2\](?= / "fixtures)}{$1.parents[3]}' tests/topologies/session/views/test_turn_state_advance.py tests/topologies/session/session_vocabulary/test_language_vocabulary.py
perl -pi -e 's{(Path\(__file__\)\.resolve\(\))\.parents\[3\]}{$1.parents[4]}' tests/topologies/session/views/test_session_views.py tests/topologies/session/session_vocabulary/test_trigger_names.py
```

5. The format of what changed, and the new files known to git:

```
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project . ruff format
git diff --name-only -z -- '*.ts' ':(exclude)*.gen.ts' | xargs -0 npx prettier --write --log-level warn
git add -A tests
```

### Content assertions

- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-954.txt" -'
```

- The folders hold 13, six, one and four files:

```
sh -c 'cd tests/topologies/session && for pair in turn_execution:13 views:6 producers:1 session_vocabulary:4; do folder=${pair%%:*}; test "$(git ls-files "$folder" | wc -l)" -eq "${pair##*:}" || { echo "$folder"; exit 1; }; done'
```

- Each of the four places is right:

```
uv run --project . python - <<'PY'
import re
from pathlib import Path

folder = Path("tests/topologies/session").resolve()
for name, up, inside in (
    ("views/test_session_views.py", 4, "harness/fixtures/golden_master/records"),
    ("views/test_turn_state_advance.py", 3, "fixtures/parked_session.record"),
    ("session_vocabulary/test_trigger_names.py", 4, "topologies/session"),
    ("session_vocabulary/test_language_vocabulary.py", 3, "fixtures/records/daily"),
):
    test = folder / name
    assert re.findall(r"parents\[(\d)\]", test.read_text()) == [str(up)], name
    assert (test.parents[up] / inside).is_dir(), name
PY
```

- `grep -qF '"tests/topologies/session/session_vocabulary/test_trigger_names.py"' scripts/checks/smallest_test_set.ts`
- `test -z "$(git ls-files tests/orchestration/turns tests/orchestration/registry tests/orchestration/language tests/orchestration/session_runs tests/orchestration/bundles)"`
- `test -z "$(git ls-files 'tests/*.py' | xargs -n1 basename | grep -v '^conftest\.py$' | sort | uniq -d)"`

### Command exit codes

- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `npx prettier --check --log-level warn scripts/checks/smallest_test_set.ts` returns 0
- `npx tsc -p scripts` returns 0
- `uv run --project . python -m pytest tests/topologies/session/turn_execution tests/topologies/session/views tests/topologies/session/producers tests/topologies/session/session_vocabulary -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_trigger_names.py` reads every module of the session, and fails when its root is wrong and it finds none.

## rules

- 10: test folders mirror the package, and a file is named for the behavior it tests.

## done criteria

The tests of the turn, the views, the producers and the vocabulary stand each in the folder of what they check.

## notes

`test_bundle_style_stack.py` holds no stack of styles any more. It asks whether a fragment of an old record stays in the view, and is named for that.

`test_run_sequence.py` sends a message to an ended session through the dispatcher. The module `run_sequence.py` of the records is not what it calls.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Files moved to the folders of what they test: one concept.
