---
id: 944
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 944 — the tests of the workspace routes have their folder

*Committed in substrate-ui.*

## scope

The 28 files that test `backend/workspace/` move from the top of `tests/` into `tests/backend/workspace/`. Those whose name ends in a sprint's number are named for what they test. Only paths change.

## prerequisites

- 941 (the helpers), 943 (the limit)

## context_files

- `../standards/python-form.md`, rule 10
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-layout.md`, "The map", `backend/workspace/`
- `scripts/checks/baselines/names.json`, `scripts/checks/baselines/private_imports.json`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name.
- No line of a test changes but one that names a test by its path.
- Every file name is unique in `tests/`.
- History does not change: the list is in card 941.

## artifact contract

### Files created

- `tests/backend/workspace/`, 28 files, by `git mv`

### Files modified

- by commands: the two baselines, and one comment in `harness/`

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything moves:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-944.txt"
test -s "${TMPDIR:-/tmp}/tests-before-944.txt"
```

2. The moves:

```
mkdir -p tests/backend/workspace
git mv tests/test_compare_one_file_474.py tests/backend/workspace/test_compare_one_file.py
git mv tests/test_diff_repositories_502.py tests/backend/workspace/test_diff_repositories.py
git mv tests/test_file_bytes_463.py tests/backend/workspace/test_file_bytes.py
git mv tests/test_file_encodings_462.py tests/backend/workspace/test_file_encodings.py
git mv tests/test_file_lines_469.py tests/backend/workspace/test_file_lines.py
git mv tests/test_file_routes_diff.py tests/test_file_routes_guards.py tests/test_file_routes_listing.py tests/test_file_routes_read.py tests/test_file_routes_search.py tests/test_file_routes_watch.py tests/test_file_routes_write.py tests/test_file_written_route.py tests/backend/workspace/
git mv tests/test_file_write_encodings_465.py tests/backend/workspace/test_file_write_encodings.py
git mv tests/test_files_list_441.py tests/backend/workspace/test_files_list.py
git mv tests/test_hunks_any_encoding_466.py tests/backend/workspace/test_hunks_any_encoding.py
git mv tests/test_no_size_limit_471.py tests/backend/workspace/test_no_size_limit.py
git mv tests/test_session_diff_412.py tests/backend/workspace/test_workspace_diff.py
git mv tests/test_session_hunks_418.py tests/backend/workspace/test_file_hunks.py
git mv tests/test_session_search_434.py tests/backend/workspace/test_workspace_search.py
git mv tests/test_session_search_435.py tests/backend/workspace/test_search_without_git.py
git mv tests/test_session_search_436.py tests/backend/workspace/test_search_unsaved_buffers.py
git mv tests/test_session_search_442.py tests/backend/workspace/test_search_names_and_paths.py
git mv tests/test_tree_find_437.py tests/backend/workspace/test_tree_find.py
git mv tests/test_workspace_files_348.py tests/backend/workspace/test_workspace_files.py
git mv tests/test_workspace_watch_349.py tests/backend/workspace/test_workspace_watch.py
git mv tests/test_workspace_write_387.py tests/backend/workspace/test_workspace_write.py
git mv tests/test_write_temp_hidden_467.py tests/backend/workspace/test_write_temp_hidden.py
find tests -name __pycache__ -type d -prune -exec rm -r {} +
```

3. What names a moved file by its path, or by a file name that changed:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json')
export MOVED=$(mktemp)
git diff --cached -M100% --diff-filter=R --name-status -- tests | cut -f2,3 > "$MOVED"
test "$(wc -l < "$MOVED")" -eq 28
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
git grep -Ilz 'tests/test_file_routes_' -- harness ':(exclude)harness/fixtures' | xargs -0 perl -pi -e 's{tests/test_file_routes_}{tests/backend/workspace/test_file_routes_}g'
```

4. The format of what changed, and the new files known to git:

```
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project . ruff format
git diff --name-only -z -- '*.ts' ':(exclude)*.gen.ts' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff --name-only -z -- '*.ts' ':(exclude)*.gen.ts' | xargs -0 npx prettier --write --log-level warn
git add -A tests
```

### Content assertions

- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-944.txt" -'
```

- `test "$(git ls-files 'tests/backend/workspace/*.py' | wc -l)" -eq 28`
- No test of these names is left at the top: `test -z "$(git ls-files tests | grep -E '^tests/test_(compare_one|diff_repos|files?_|hunks|no_size|session_(diff|hunks|search)|tree_find|workspace_(files|watch|write)|write_temp)')"`
- `sh -c '! git grep -nE "tests/test_(file_routes|session_search|workspace_write)" -- harness scripts WORKING_AGREEMENT.md ":(exclude)harness/fixtures" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'`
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
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "*.ts" ":(exclude)*.gen.ts" | xargs -0 npx prettier --check --log-level warn'` returns 0
- `npm run --silent typecheck` returns 0
- `uv run --project . python -m pytest tests/backend/workspace -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 10: test folders mirror the package, and a file is named for the behavior it tests.

## done criteria

Every test of `backend/workspace/` stands in `tests/backend/workspace/` under a name that says what it tests.

## notes

`test_session_search_434.py`, `_435`, `_436` and `_442` differed only in the number. Each is named now for its own part of the search: in repositories, without git, over unsaved buffers, and over names and paths.

The two files named `test_catalog.py`, which the last assertion passes over, get their own names in cards 950 and 953.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One folder filled, with what names its files: one concept.
