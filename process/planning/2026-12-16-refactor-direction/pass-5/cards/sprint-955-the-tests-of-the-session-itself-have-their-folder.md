---
id: 955
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 955 — the tests of the session itself have their folder

*Committed in substrate-ui.*

## scope

The 31 files that test the topology of the session as a whole, its events, its errors or the import of its modules go to the top of `tests/topologies/session/`. The script that finds the tests of a changed file looks for them where they are now. The working agreement says how `tests/` is laid out. `tests/orchestration/` holds the two files that card 957 takes out.

## prerequisites

- 941–954

## context_files

- `../standards/python-form.md`, rules 10 and 14
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-layout.md`, "The map", `topologies/session/` and the three files placed by the supervisor's ruling
- `scripts/checks/smallest_test_set.ts`
- `tests/orchestration/test_modules_import_alone.py`, `ROOT`
- `WORKING_AGREEMENT.md`, the row of the Python tests

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name, and each keeps its limit: `topologies` is in `LIMITED_FOLDERS`.
- No line of a test changes but one that names a test by its path, and the root of `test_modules_import_alone.py`. A folder of `tests/orchestration/` and `tests/topologies/session/` stand at the same depth.
- Every file name is unique in `tests/`.
- History does not change: the list is in card 941.

## artifact contract

### Files created

- `tests/topologies/session/`, 31 more files, by `git mv`

### Files modified

- by hand: `scripts/checks/smallest_test_set.ts`, `WORKING_AGREEMENT.md`
- by commands: `test_modules_import_alone.py`, `scripts/checks/baselines/names.json`, and what else names a moved file

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything moves:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-955.txt"
test -s "${TMPDIR:-/tmp}/tests-before-955.txt"
```

2. The moves:

```
git mv tests/orchestration/applications/test_golden_master.py tests/orchestration/background_work/test_background_bash_real_model.py tests/orchestration/background_work/test_background_notice.py tests/orchestration/background_work/test_background_notice_real_model.py tests/orchestration/prompts/test_compaction_vocabulary.py tests/orchestration/prompts/test_prompt_vocabulary.py tests/orchestration/test_modules_import_alone.py tests/orchestration/vocabulary/test_refusals.py tests/topologies/session/
git mv tests/orchestration/session/test_harness_calls_recorded.py tests/orchestration/session/test_harness_reasoning_frames.py tests/orchestration/session/test_harness_tool_calls.py tests/orchestration/session/test_interrupt_end_to_end.py tests/orchestration/session/test_kind_names.py tests/orchestration/session/test_native_streaming_frames.py tests/orchestration/session/test_reply_and_return.py tests/orchestration/session/test_reply_usage_real_model.py tests/topologies/session/
git mv tests/orchestration/session/test_session_declared.py tests/orchestration/session/test_session_errors_name_the_value.py tests/orchestration/session/test_session_exit_no_model_call.py tests/orchestration/session/test_session_producers.py tests/orchestration/session/test_session_scripted_record.py tests/orchestration/session/test_session_started_instrument.py tests/topologies/session/
git mv tests/orchestration/session/test_session_topology_failure_modes.py tests/orchestration/session/test_session_topology_order.py tests/orchestration/session/test_session_topology_refuses_all_completed.py tests/orchestration/session/test_session_topology_scripted_turns.py tests/orchestration/session/test_session_topology_three_turns.py tests/topologies/session/
git mv tests/orchestration/session/test_settings_change.py tests/orchestration/session/test_termination_set_once.py tests/orchestration/session/test_tool_progress.py tests/orchestration/session/test_turn_returns_once_under_streaming_guard.py tests/topologies/session/
find tests -name __pycache__ -type d -prune -exec rm -r {} +
find tests -type d -empty -delete
```

3. What names a moved file by its path:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json')
export MOVED=$(mktemp)
git diff --cached -M100% --diff-filter=R --name-status -- tests | cut -f2,3 > "$MOVED"
test "$(wc -l < "$MOVED")" -eq 31
git grep -Ilz 'test' -- "${LIVE[@]}" | xargs -0 perl -pi -e '
  BEGIN {
    open my $list, "<", $ENV{MOVED} or die;
    while (<$list>) { chomp; my ($old, $new) = split /\t/; $path{$old} = $new }
    $paths = join "|", map { quotemeta } sort { length $b <=> length $a } keys %path;
  }
  next if /^\| 20\d\d-/;
  s{(?<![\w./-])((?:substrate-ui/)?)($paths)(?![\w/])}{$1$path{$2}}g;
'
```

4. The root of the repository, for the test that stood in `tests/orchestration/` itself:

```
perl -pi -e 's{^ROOT = Path\(__file__\)\.resolve\(\)\.parents\[2\]}{ROOT = Path(__file__).resolve().parents[3]}' tests/topologies/session/test_modules_import_alone.py
```

5. **`scripts/checks/smallest_test_set.ts`**, the function `testsOfChangedData`, whole. The tests of a folder stand in the folder of the same path under `tests/`, so the path is the answer. New:

```ts
function testsOfChangedData(changed: string[]): string[] {
  const data = changed.filter(
    (path) =>
      !path.endsWith(".py") &&
      (path.startsWith("topologies/session/") || path.startsWith("backend/applications/")),
  );
  const folders = new Set(
    data.map((path) => {
      const depth = path.startsWith("backend/applications/") ? 2 : 3;
      return posix.join("tests", ...path.split("/").slice(0, depth));
    }),
  );
  return [...folders].flatMap((folder) => walk(folder, isTest));
}
```

6. **`WORKING_AGREEMENT.md`**, the row of the Python tests. Old:

```
| Python tests (real server over HTTP) | `tests/*.py` | `npm run test:py`. |
```

New:

```
| Python tests | `tests/`: a folder for each folder of `backend/`, `command_line/` and `topologies/session/`, then `tests/harness/` and `tests/scripts/`; the helpers several of them share in `tests/support/`, the committed records and tables in `tests/fixtures/` | `npm run test:py`. A test stands in the folder of the module whose behavior it checks, and its file is named for that behavior. pytest imports a test by its bare name, so no two files of `tests/` have the same one, and no folder of it has an `__init__.py`. |
```

7. The format of what changed, and the new files known to git:

```
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project . ruff format
npx prettier --write --log-level warn scripts/checks/smallest_test_set.ts
git add -A tests
```

### Content assertions

- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-955.txt" -'
```

- The top of the folder holds 36 files, and what is left elsewhere is what the deck names:

```
test "$(git ls-files tests/topologies/session | grep -cE '^tests/topologies/session/[^/]+\.py$')" -eq 36
test "$(git ls-files tests/orchestration | tr '\n' ' ')" = "tests/orchestration/background_work/test_background_four_steps.py tests/orchestration/session/test_parked_session_record_sources_agree.py "
test "$(git ls-files tests | grep -E '^tests/[^/]+$' | tr '\n' ' ')" = "tests/conftest.py tests/test_substrate_import_boundary.py "
```

- Every folder of tests has its folder in the code:

```
sh -c 'git ls-files tests/backend tests/command_line tests/topologies | xargs -n1 dirname | sort -u | sed "s|^tests/||" | while read -r folder; do test -d "$folder" || { echo "$folder"; exit 1; }; done'
```

- No file name ends in a sprint's number, and none stands twice: `test -z "$(git ls-files 'tests/*.py' | grep -E '_[0-9]+[a-z]?\.py$')" && test -z "$(git ls-files 'tests/*.py' | xargs -n1 basename | grep -v '^conftest\.py$' | sort | uniq -d)"`
- Every test in a limited folder has a limit:

```
uv run --project . python - tests/backend/applications tests/command_line tests/fixtures tests/orchestration tests/support tests/topologies <<'PY'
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

- A changed text of the session, and a changed manifest of an application, each name their tests. The command puts both files back:

```
bash -c '
set -eu
text=topologies/session/prompt_assembly/guidance_bundles/shipped/harness/methodology.md
manifest=$(git ls-files "backend/applications/manifests/*.toml" | grep -v "/.*\.bundle/" | head -1)
kept=$(mktemp -d); cp "$text" "$kept/text"; cp "$manifest" "$kept/manifest"
trap "cp \"$kept/text\" \"$text\"; cp \"$kept/manifest\" \"$manifest\"" EXIT
printf "\n" >> "$text"; printf "\n" >> "$manifest"
npx tsx scripts/checks/smallest_test_set.ts > "$kept/found"
grep -q "tests/topologies/session/prompt_assembly/guidance_bundles/test_standard_bundle.py" "$kept/found"
grep -q "tests/backend/applications/test_shipped_manifests.py" "$kept/found"
'
```

- Every test the script names is a file: `sh -c 'grep -oE "\"tests/[^\"]+\.py\"" scripts/checks/smallest_test_set.ts | tr -d "\"" | while read -r named; do test -f "$named" || { echo "$named"; exit 1; }; done'`
- No live file names a test of the app that is not there:

```
sh -c 'git grep -hoE "(^|[^/A-Za-z0-9_.-])(substrate-ui/)?tests/[A-Za-z0-9_/]+\.py" -- scripts harness src package.json .github .pre-commit-config.yaml WORKING_AGREEMENT.md backend ":(exclude)harness/fixtures" ":(exclude)src/renderer/vocabulary/signals" | grep -oE "tests/.*" | sort -u | while read -r named; do test -f "$named" || git grep -hE "^\| 20[0-9]{2}-" -- WORKING_AGREEMENT.md | grep -qF "$named" || { echo "$named"; exit 1; }; done'
```

### Command exit codes

- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python scripts/checks/check_file_size.py` returns 0
- `npx prettier --check --log-level warn scripts/checks/smallest_test_set.ts` returns 0
- `npx eslint scripts/checks/smallest_test_set.ts` returns 0
- `npx tsc -p scripts` returns 0
- `sh -c 'uv run --project . python -m pytest tests/topologies/session/test_*.py tests/orchestration -q -p no:cacheprovider -m "not realmodel"'` returns 0

## observation contract

None; the card changes no behavior of the app.

## rules

- 10: a test of a module at the top of a package stands at the top of that package's folder of tests.
- 12: the place of a test follows from the place of the code. The script no longer keeps a second list of folder names.

## done criteria

Every test that the form places stands in its folder, and `tests/` is laid out as the code is.

## notes

Today `testsOfChangedData` looks for the tests of `topologies/session/prompt_assembly/` in `tests/orchestration/prompt_assembly/`, which has never been there, and finds none. It finds them now.

`tests/conftest.py` keeps `"orchestration"` in `LIMITED_FOLDERS` while two files are there. Card 957 takes them and the word out.

`test_golden_master.py` compares the records of the session's two declarations, `session` and `daily`.

The whole suite runs once at the close of the pass (G1).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] The last folder filled, with what reads the layout: one concept.
