---
id: 953
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 953 — the tests of the sessions and their records have their folders

*Committed in substrate-ui.*

## scope

Four folders of `topologies/session/` get their folder of tests: `session_management/` with its `session_catalog/` and `session_creation/`, `session_records/` with its `run_lineage/`, `session_inputs/`, and `workspace_access/`. They take 39 files, 34 of `tests/orchestration/` and five of the top of `tests/`. Only paths change.

## prerequisites

- 941, 942, 943
- 945 (gives the route's test of a plain folder a name of its own)
- 950 (gives the catalog of the measures a name of its own)

## context_files

- `../standards/python-form.md`, rule 10
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-layout.md`, "The map", the seven folders
- `tests/orchestration/registry/test_manifest_on_disk.py`, `tests/orchestration/opening/test_claude_code_transcript.py`, `tests/orchestration/session/test_session_record_turns.py`, `tests/test_attachment_marks_452.py`, the lines with `__file__`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name, and each keeps its limit: `topologies` is in `LIMITED_FOLDERS`. The five files from the top of `tests/` get it; their slowest test takes 0.2 seconds (the deck).
- No line of a test changes but one that names a test by its path, and those that work out a place from the test's own.
- Every file name is unique in `tests/`.
- History does not change: the list is in card 941.

## artifact contract

### Files created

- the seven folders under `tests/topologies/session/`, 39 files, by `git mv`

### Files modified

- by commands: four of the moved tests, `scripts/checks/baselines/names.json`, `WORKING_AGREEMENT.md`, one comment in `src/renderer/`

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything moves:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-953.txt"
test -s "${TMPDIR:-/tmp}/tests-before-953.txt"
```

2. The moves. The sessions, their catalog and how one is made:

```
mkdir -p tests/topologies/session/session_management/session_catalog tests/topologies/session/session_management/session_creation
git mv tests/orchestration/background_work/test_background_work.py tests/orchestration/background_work/test_session_end_stops_tasks.py tests/orchestration/background_work/test_task_table_owner.py tests/orchestration/session/test_session_continued.py tests/orchestration/session_ending/test_session_ending.py tests/orchestration/test_state_folders.py tests/orchestration/workspace/test_plain_folder.py tests/topologies/session/session_management/
git mv tests/orchestration/registry/test_registry_consolidated.py tests/topologies/session/session_management/test_session_rules.py
git mv tests/orchestration/registry/test_registry_core.py tests/topologies/session/session_management/test_sessions.py
git mv tests/orchestration/registry/test_boot_scan_concurrent.py tests/orchestration/registry/test_boot_scan_restart.py tests/orchestration/registry/test_by_name.py tests/orchestration/registry/test_driver_parameters.py tests/orchestration/registry/test_end_callbacks.py tests/orchestration/registry/test_manifest_on_disk.py tests/orchestration/registry/test_name_collision.py tests/orchestration/registry/test_name_index.py tests/topologies/session/session_management/session_catalog/
git mv tests/orchestration/registry/test_catalog.py tests/topologies/session/session_management/session_catalog/test_session_catalog.py
git mv tests/test_session_registry_boot_scan_preserves_ended.py tests/topologies/session/session_management/session_catalog/test_boot_scan_preserves_ended.py
git mv tests/orchestration/opening/test_claude_code_transcript.py tests/topologies/session/session_management/session_creation/
git mv tests/test_old_tilde_workspace_159.py tests/topologies/session/session_management/session_creation/test_old_tilde_workspace.py
git mv tests/test_session_tool_suite_composition_228.py tests/topologies/session/session_management/session_creation/test_session_tool_suite_composition.py
```

The records, the inputs and the workspace:

```
mkdir -p tests/topologies/session/session_records/run_lineage tests/topologies/session/session_inputs tests/topologies/session/workspace_access
git mv tests/orchestration/delegation/test_delegate_context_slice.py tests/orchestration/records/test_record_catalog_cache.py tests/orchestration/records/test_record_views.py tests/orchestration/session/test_session_record_turns.py tests/topologies/session/session_records/
git mv tests/orchestration/runs/test_parent_links.py tests/orchestration/runs/test_run_record.py tests/topologies/session/session_records/run_lineage/
git mv tests/orchestration/inputs/test_cancel_wait.py tests/orchestration/registry/test_append_event.py tests/orchestration/registry/test_interrupt_pending.py tests/orchestration/registry/test_running_handles.py tests/orchestration/session/test_interrupt_during_bootstrap.py tests/topologies/session/session_inputs/
git mv tests/test_attachment_marks_452.py tests/topologies/session/session_inputs/test_attachment_marks.py
git mv tests/orchestration/workspace/test_recent_workspaces.py tests/orchestration/workspace/test_workspace.py tests/orchestration/workspace/test_workspace_folder.py tests/topologies/session/workspace_access/
git mv tests/orchestration/workspace/test_defect_existing_branch.py tests/topologies/session/workspace_access/test_existing_branch.py
git mv tests/test_workspace_temp_paths_093c.py tests/topologies/session/workspace_access/test_workspace_temp_paths.py
find tests -name __pycache__ -type d -prune -exec rm -r {} +
find tests -type d -empty -delete
```

3. What names a moved file by its path, or by a file name that changed:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json')
export MOVED=$(mktemp)
git diff --cached -M100% --diff-filter=R --name-status -- tests | cut -f2,3 > "$MOVED"
test "$(wc -l < "$MOVED")" -eq 39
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

4. The places a test works out from its own. `tests/` is three folders up from a folder of `tests/topologies/session/` and four from a folder in one; the root is one further:

```
perl -pi -e 's{(Path\(__file__\)(?:\.resolve\(\))?)\.parents\[2\](?= / "fixtures")}{$1.parents[4]}' tests/topologies/session/session_management/session_catalog/test_manifest_on_disk.py tests/topologies/session/session_management/session_creation/test_claude_code_transcript.py
perl -pi -e 's{(Path\(__file__\)\.resolve\(\))\.parents\[2\](?= / "fixtures")}{$1.parents[3]}' tests/topologies/session/session_records/test_session_record_turns.py
perl -pi -e 's{Path\(__file__\)\.resolve\(\)\.parent\.parent}{Path(__file__).resolve().parents[4]}' tests/topologies/session/session_inputs/test_attachment_marks.py
```

5. The format of what changed, and the new files known to git:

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
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-953.txt" -'
```

- The folders hold nine, ten, three, four, two, six and five files:

```
sh -c 'cd tests/topologies/session && for pair in session_management:9 session_management/session_catalog:10 session_management/session_creation:3 session_records:4 session_records/run_lineage:2 session_inputs:6 workspace_access:5; do folder=${pair%%:*}; test "$(git ls-files "$folder" | grep -cE "^$folder/[^/]+\.py$")" -eq "${pair##*:}" || { echo "$folder"; exit 1; }; done'
```

- Each of the four places is right:

```
uv run --project . python - <<'PY'
import re
from pathlib import Path

folder = Path("tests/topologies/session").resolve()
for name, up, inside in (
    ("session_management/session_catalog/test_manifest_on_disk.py", 4, "fixtures/sessions"),
    ("session_management/session_creation/test_claude_code_transcript.py", 4, "fixtures"),
    ("session_records/test_session_record_turns.py", 3, "fixtures"),
    ("session_inputs/test_attachment_marks.py", 4, "src/renderer"),
):
    test = folder / name
    assert re.findall(r"parents\[(\d)\]", test.read_text()) == [str(up)], name
    assert (test.parents[up] / inside).is_dir(), name
PY
```

- `test -z "$(git ls-files tests/orchestration/registry tests/orchestration/workspace tests/orchestration/records tests/orchestration/runs tests/orchestration/inputs tests/orchestration/opening tests/orchestration/session_ending | grep -vE 'test_(lazy_turn_index|turn_lock_timeout)\.py$')"`
- `sh -c '! git grep -n "test_attachment_marks_452" -- src harness scripts tests WORKING_AGREEMENT.md ":(exclude)harness/fixtures" ":(exclude)src/renderer/vocabulary/signals" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'`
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
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "*.ts" ":(exclude)*.gen.ts" | xargs -0 npx prettier --check --log-level warn'` returns 0
- `npm run --silent typecheck` returns 0
- `uv run --project . python -m pytest tests/topologies/session/session_management tests/topologies/session/session_records tests/topologies/session/session_inputs tests/topologies/session/workspace_access -q -p no:cacheprovider -m "not realmodel"` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 10: test folders mirror the package, with its folders inside folders. Two folders of the package hold a module `catalog.py`, and each test says in its name which catalog it checks.
- 17: the class is `Sessions`. Nothing in the code is a registry any more.

## done criteria

The tests of the sessions, their records, their inputs and their workspaces stand each in the folder of what they check.

## notes

Card 419's correction gives the temporary-path test an explicit non-temporary fixture, so it no longer derives a workspace from `__file__`. Its move remains among the same 39 files; only the obsolete locator rewrite and locator assertion leave this card.

`test_running_handles.py` calls the interrupter in every case, so it stands with the inputs. `test_interrupt_during_bootstrap.py` does too.

`test_session_registry_boot_scan_preserves_ended.py` makes an app, and reads what its catalog gives. The scan is the catalog's.

`from session_records import …` in `tests/command_line/` still finds the module beside its test. `tests/topologies/session/session_records/` has no `__init__.py`, and Python prefers a module to such a folder wherever the two stand on the path. The deck names the probe.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Files moved to the folders of what they test: one concept.
