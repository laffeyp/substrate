---
id: 950
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 950 — the tests of the language analysis have their folders

*Committed in substrate-ui.*

## scope

The tests of `topologies/session/language_analysis/` stand in two places, `tests/language/` and `tests/orchestration/language/`. They go to `tests/topologies/session/language_analysis/`, with `text_measurement/` and its `catalog/` below it as in the package. `tests/language/__init__.py` goes with its reason: no two files share a name any more.

## prerequisites

- 941, 942, 943
- 555 (adds `test_numbers_are_pinned.py`)

## context_files

- `../standards/python-form.md`, rules 5 and 10
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-layout.md`, "The map", the three folders of `language_analysis/`
- `tests/language/__init__.py`
- `tests/language/test_language_measures_304.py`, `test_language_windows_306.py`, `test_numbers_are_pinned.py`, the lines with `__file__`
- `tests/orchestration/language/test_language_lines.py`, `test_language_producer.py`, the lines with `__file__`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name.
- No line of a test changes but one that names a test by its path, and those that work out a place from the test's own.
- The tests of `tests/language/` get the limit of 30 seconds their new folder has. The slowest takes 1.9 seconds (the deck).
- History does not change: the list is in card 941.

## artifact contract

### Files created

- `tests/topologies/session/language_analysis/`, seven files; `text_measurement/`, six; `text_measurement/catalog/`, one; by `git mv`

### Files removed

- `tests/language/__init__.py`

### Files modified

- by commands: the own places of five of the moved tests, `scripts/checks/baselines/names.json`, `WORKING_AGREEMENT.md`

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything moves:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-950.txt"
test -s "${TMPDIR:-/tmp}/tests-before-950.txt"
```

2. The moves:

```
mkdir -p tests/topologies/session/language_analysis/text_measurement/catalog
git mv tests/orchestration/language/test_defect_final_reply_rule.py tests/topologies/session/language_analysis/test_final_reply_rule.py
git mv tests/orchestration/language/test_language_intents.py tests/orchestration/language/test_language_lines.py tests/orchestration/language/test_language_lines_record_order.py tests/orchestration/language/test_language_producer.py tests/orchestration/language/test_language_view.py tests/orchestration/language/test_settings.py tests/topologies/session/language_analysis/
git mv tests/language/test_language_drift_305.py tests/topologies/session/language_analysis/text_measurement/test_language_drift.py
git mv tests/language/test_language_measures_304.py tests/topologies/session/language_analysis/text_measurement/test_language_measures.py
git mv tests/language/test_language_windows_306.py tests/topologies/session/language_analysis/text_measurement/test_language_windows.py
git mv tests/language/test_lexicons_303.py tests/topologies/session/language_analysis/text_measurement/test_lexicons.py
git mv tests/language/test_numbers_are_pinned.py tests/language/test_profile_instrument.py tests/topologies/session/language_analysis/text_measurement/
git mv tests/language/test_catalog.py tests/topologies/session/language_analysis/text_measurement/catalog/test_measure_catalog.py
git rm -q tests/language/__init__.py
find tests -name __pycache__ -type d -prune -exec rm -r {} +
find tests -type d -empty -delete
```

3. What names a moved file by its path, or by a file name that changed:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json')
export MOVED=$(mktemp)
git diff --cached -M100% --diff-filter=R --name-status -- tests | cut -f2,3 > "$MOVED"
test "$(wc -l < "$MOVED")" -eq 14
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

4. The places a test works out from its own. In `text_measurement/` the root is five folders up and `tests/` four; in `language_analysis/` `tests/` is three up:

```
perl -pi -e 's{^(ROOT = Path\(__file__\)\.resolve\(\))\.parents\[2\]}{$1.parents[5]}' tests/topologies/session/language_analysis/text_measurement/test_language_measures.py tests/topologies/session/language_analysis/text_measurement/test_language_windows.py
perl -pi -e 's{(Path\(__file__\)\.resolve\(\))\.parents\[1\](?= / "fixtures")}{$1.parents[4]}' tests/topologies/session/language_analysis/text_measurement/test_numbers_are_pinned.py
perl -pi -e 's{(Path\(__file__\)\.resolve\(\))\.parents\[2\]}{$1.parents[3]}' tests/topologies/session/language_analysis/test_language_lines.py tests/topologies/session/language_analysis/test_language_producer.py
```

5. The format of what changed, and the new files known to git:

```
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project . ruff format
git add -A tests
```

### Content assertions

- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-950.txt" -'
```

- `test "$(git ls-files 'tests/topologies/session/language_analysis/*.py' | wc -l)" -eq 14`
- `test ! -e tests/language && test "$(git ls-files tests/orchestration/language)" = "tests/orchestration/language/test_language_vocabulary.py"`
- No folder of `tests/` is a package: `test -z "$(git ls-files 'tests/**/__init__.py' 'tests/__init__.py')"`
- The pinned numbers and the replies are still read: `test "$(grep -hoE 'parents\[[0-9]\]' tests/topologies/session/language_analysis/text_measurement/*.py | sort | uniq -c | tr -s ' ' | tr '\n' ';')" = " 1 parents[4]; 2 parents[5];"`
- Every file name is unique: `test -z "$(git ls-files 'tests/*.py' | xargs -n1 basename | grep -v '^conftest\.py$' | sort | uniq -d)"`

### Command exit codes

- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python -m pytest tests/topologies/session/language_analysis -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: no `__init__.py` holds a docstring alone. This one is not needed.
- 10: test folders mirror the package, with its folders inside folders.

## done criteria

The tests of the language analysis stand in one folder, laid out as the package is.

## notes

`tests/language/` was a package so that its `test_catalog.py` did not meet the one of the sessions. This one is named for what it checks, the catalog of the measures. The other gets its own name in card 953.

The path `tests/language/` was a package in `sys.modules` under the name `language`. Nothing imports it.

`docs/language/` names `tests/test_language_…` in five dated documents. Those are paths of substrate, from before the module moved to the app, and stay.

`test_language_vocabulary.py` checks the kinds of the vocabulary, and card 954 moves it.

In `test_language_lines.py` nothing reads `ROOT`. It is kept right, and the next writers take it out.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One folder of the package mirrored: one concept.
