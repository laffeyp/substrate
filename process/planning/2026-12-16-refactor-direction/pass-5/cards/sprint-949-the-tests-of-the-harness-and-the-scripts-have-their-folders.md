---
id: 949
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 949 — the tests of the harness and the scripts have their folders

*Committed in substrate-ui.*

## scope

The six files that test `harness/` and `process/` go to `tests/harness/`. The 13 that test a script go to `tests/scripts/`, beside the two that cards 856 and 894 put there. The generators that name two of these tests in the files they write name them at their new place, and the files are written again.

## prerequisites

- 941, 942, 943
- 851–865, 876–895, 900 (the scripts and their tests as this card takes them)
- 901–939 (change three of the tests of the harness)

## context_files

- `../standards/python-form.md`, rule 10
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 5, "Scripts and tests"
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-layout.md`, "The map", `harness/` and `scripts/`
- `scripts/generate/gen_kinds.py`, `scripts/generate/gen_signals.py`, the lines that name a test
- `tests/test_sync_kernel.py`, `SCRIPT`; `tests/test_installed_substrate_boundary.py`, `UI`
- `tests/orchestration/session/test_parked_session_resumes.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name.
- No line of a test changes but one that names a test by its path, and those that work out a place from the test's own.
- The generated files change in the line that names their test, and nowhere else.
- Every file name is unique in `tests/`.
- History does not change: the list is in card 941.

## artifact contract

### Files created

- `tests/harness/`, six files; `tests/scripts/`, 13 more; by `git mv`

### Files modified

- by commands: the own places of 12 of the moved tests; `scripts/generate/gen_kinds.py`, `gen_signals.py` and the files they write; `scripts/checks/smallest_test_set.ts`; `WORKING_AGREEMENT.md`; `RUNBOOK-2026-12-18-project-r13.md`

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything moves:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-949.txt"
test -s "${TMPDIR:-/tmp}/tests-before-949.txt"
```

2. The moves:

```
mkdir -p tests/harness
git mv tests/test_build_breakdown.py tests/test_harness_embedded_python.py tests/test_harness_session_shapes_fixture.py tests/test_observation_tool.py tests/test_plan_waves.py tests/test_store_compatibility.py tests/harness/
git mv tests/test_check_baseline_gates.py tests/test_check_complexity.py tests/test_check_dead_code.py tests/test_check_server_refs.py tests/test_fold_entries.py tests/test_installed_substrate_boundary.py tests/test_read_trace.py tests/test_runtime_packaging.py tests/test_shell_scripts_name_real_modules.py tests/test_signals_generated.py tests/test_sync_kernel.py tests/orchestration/session/test_parked_session_resumes.py tests/scripts/
git mv tests/test_envelope_kinds_generated_096.py tests/scripts/test_envelope_kinds_generated.py
find tests -name __pycache__ -type d -prune -exec rm -r {} +
```

3. What names a moved file by its path, or by a file name that changed:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json')
export MOVED=$(mktemp)
git diff --cached -M100% --diff-filter=R --name-status -- tests | cut -f2,3 > "$MOVED"
test "$(wc -l < "$MOVED")" -eq 19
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

4. The root of the repository, which each of these found one folder up and finds two folders up; and the fixtures, for the test that stood deeper before:

```
perl -pi -e 's{Path\(__file__\)\.resolve\(\)\.(?:parent\.parent|parents\[1\])}{Path(__file__).resolve().parents[2]}' tests/harness/test_build_breakdown.py tests/harness/test_harness_embedded_python.py tests/harness/test_harness_session_shapes_fixture.py tests/harness/test_observation_tool.py tests/harness/test_plan_waves.py tests/harness/test_store_compatibility.py tests/scripts/test_check_server_refs.py tests/scripts/test_installed_substrate_boundary.py tests/scripts/test_runtime_packaging.py tests/scripts/test_shell_scripts_name_real_modules.py tests/scripts/test_sync_kernel.py
perl -pi -e 's{Path\(__file__\)\.parents\[2\](?= / "fixtures")}{Path(__file__).parents[1]}' tests/scripts/test_parked_session_resumes.py
```

5. The format of what changed, the generated files, and the new files known to git:

```
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project . ruff format
git diff --name-only -z -- '*.ts' ':(exclude)*.gen.ts' | xargs -0 npx prettier --write --log-level warn
uv run --project . python scripts/generate/gen_signals.py
uv run --project . python scripts/generate/gen_kinds.py
git add -A tests
```

### Content assertions

- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-949.txt" -'
```

- `test "$(git ls-files 'tests/harness/*.py' | wc -l)" -eq 6 && test "$(git ls-files 'tests/scripts/*.py' | wc -l)" -eq 15`
- No moved test counts its place as before: `sh -c '! git grep -nE "Path\(__file__\)\.resolve\(\)\.(parent\.parent|parents\[1\])" -- tests/harness tests/scripts'`
- The generated files name the tests where they are, and changed in nothing else:

```
sh -c 'test -z "$(git diff HEAD -U0 -- signals_gen.py "*.gen.ts" | grep -E "^[-+][^-+]" | grep -vE "tests/(scripts/)?test_(signals_generated|envelope_kinds_generated)")"'
```

- Every test `smallest_test_set.ts` names is a file: `sh -c 'grep -oE "\"tests/[^\"]+\.py\"" scripts/checks/smallest_test_set.ts | tr -d "\"" | while read -r named; do test -f "$named" || { echo "$named"; exit 1; }; done'`
- `sh -c '! git grep -nE "tests/test_(check_|fold_|sync_|runtime_|installed_|read_trace|shell_|signals_gen|envelope|observation|plan_waves|build_break|store_comp|harness_)" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)captures" ":(exclude)handoffs" ":(exclude)harness/fixtures" ":(exclude)src/renderer/vocabulary/signals" ":(exclude)BLACKBOARD.md" ":(exclude)KIT_DIARY.md" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'`
- `test -z "$(git ls-files 'tests/*.py' | xargs -n1 basename | grep -v '^conftest\.py$' | sort | uniq -d | grep -v '^test_catalog\.py$')"`

### Command exit codes

- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `uv run --project . ruff check tests scripts` returns 0
- `uv run --project . ruff format --check tests scripts` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/generate/gen_signals.py --check` returns 0
- `uv run --project . python scripts/generate/gen_kinds.py --check` returns 0
- `npm run --silent typecheck` returns 0
- `npx tsc -p scripts` returns 0
- `npx prettier --check --log-level warn scripts/checks/smallest_test_set.ts` returns 0
- `npx tsx scripts/checks/smallest_test_set.ts` returns 0
- `uv run --project . python -m pytest tests/harness tests/scripts -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_sync_kernel.py`, `test_runtime_packaging.py` and `test_installed_substrate_boundary.py` start their scripts from the new place.

## rules

- 10: the form gives the harness and the scripts each a folder of tests.
- The plan, pass 5: `test_parked_session_resumes.py` "follows the script". It calls nothing of the app but `gen_parked_session_record.py` and the event it sends.

## done criteria

Every test of a script, of the harness and of the planning tools stands in the folder of what it tests.

## notes

`tests/scripts/` is one folder, not five. The form names it so, and cards 856 and 894 have put two tests there.

`tests/scripts/` and `tests/harness/` hide nothing. `scripts/` and `harness/` have no `__init__.py`, so Python joins folders of one name on the path, and `scripts.generate` is found as before. The deck names the probe.

`test_installed_substrate_boundary.py` stands with the scripts because it checks what `install-local-substrate.sh` leaves, and names that script.

If `test_installed_substrate_boundary.py` says that the installed substrate differs from the checkout, `bash scripts/release/install-local-substrate.sh` puts it right, and the test runs again.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Files moved to the folders of what they test: one concept.
