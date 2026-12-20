---
id: 945
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 945 — the tests of the session routes have their folder

*Committed in substrate-ui.*

## scope

The 55 files that test `backend/sessions/` move from the top of `tests/` into `tests/backend/sessions/`. Those whose name ends in a sprint's number, or tells of a review, are named for what they test. Only paths change.

## prerequisites

- 941 (the helpers), 942 (the fixtures), 943 (the limit)

## context_files

- `../standards/python-form.md`, rule 10
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-layout.md`, "The map", `backend/sessions/`
- `tests/test_continue_from_494.py`, `FIXTURE`; `tests/test_damage_inside_a_record.py`, `FIXTURE_RECORD`
- `WORKING_AGREEMENT.md`, the row of `FolderListing`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name.
- No line of a test changes but one that names a test by its path, and the two that work out where `tests/fixtures/` is.
- Every file name is unique in `tests/`.
- History does not change: the list is in card 941.

## artifact contract

### Files created

- `tests/backend/sessions/`, 55 files, by `git mv`

### Files modified

- by commands: `scripts/checks/baselines/names.json`, `WORKING_AGREEMENT.md`, two comments in `harness/shakeout/`
- by hand: `test_continue_from.py`, `test_damage_inside_a_record.py`, one row of `WORKING_AGREEMENT.md`

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything moves:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-945.txt"
test -s "${TMPDIR:-/tmp}/tests-before-945.txt"
```

2. The moves. First the files that keep their names:

```
mkdir -p tests/backend/sessions
git mv tests/test_create_refusals.py tests/test_daemon_control_determinism.py tests/test_damage_inside_a_record.py tests/test_esc_while_a_long_session_loads.py tests/test_event_stream_routes.py tests/test_patch_refusals.py tests/test_server_agent_compat.py tests/test_server_session_410_after_end.py tests/test_server_session_by_name.py tests/test_server_session_create.py tests/test_server_session_create_tools.py tests/test_server_session_delete.py tests/test_server_session_driver_params.py tests/test_server_session_end.py tests/test_server_session_interrupt.py tests/test_server_session_isolate.py tests/test_server_session_list.py tests/test_server_session_patch.py tests/test_server_session_patch_bundle.py tests/test_server_session_patch_per_turn.py tests/test_server_session_patch_tools.py tests/test_server_session_queue_cap.py tests/test_server_session_role.py tests/test_server_session_sse.py tests/test_server_session_tags.py tests/test_server_session_turn.py tests/test_server_session_turn_context.py tests/test_session_language_single_flight.py tests/test_turn_refusals.py tests/test_workspaces_route.py tests/backend/sessions/
```

Then the files that get a new name:

```
git mv tests/test_attachment_images_460.py tests/backend/sessions/test_attachment_images.py
git mv tests/test_cli_driver_workspace_114.py tests/backend/sessions/test_cli_driver_workspace.py
git mv tests/test_continue_from_494.py tests/backend/sessions/test_continue_from.py
git mv tests/test_daemon_uses_standard_121.py tests/backend/sessions/test_standard_bundle_by_default.py
git mv tests/test_dellm_slash_122.py tests/backend/sessions/test_dellm_slash.py
git mv tests/test_driver_slash_pass_through_123.py tests/backend/sessions/test_driver_slash_pass_through.py
git mv tests/test_end_interrupts_running_turn_107.py tests/backend/sessions/test_end_interrupts_running_turn.py
git mv tests/test_harness_drivers_129.py tests/backend/sessions/test_mcp_endpoint.py
git mv tests/test_language_in_child_722.py tests/backend/sessions/test_language_in_child.py
git mv tests/test_language_route_168.py tests/backend/sessions/test_language_route.py
git mv tests/test_language_shift_route_172.py tests/backend/sessions/test_language_shift_route.py
git mv tests/test_model_class_278_daemon.py tests/backend/sessions/test_default_guidance_level.py
git mv tests/test_plain_folder_497.py tests/backend/sessions/test_create_in_a_plain_folder.py
git mv tests/test_reread_language_characterization.py tests/backend/sessions/test_language_answers.py
git mv tests/test_reread_tables_characterization.py tests/backend/sessions/test_tasks_runs_and_children.py
git mv tests/test_run_routes_182.py tests/backend/sessions/test_run_routes.py
git mv tests/test_server_piece_b_review_folds.py tests/backend/sessions/test_session_routes.py
git mv tests/test_server_session_patch_guidance_161.py tests/backend/sessions/test_server_session_patch_guidance.py
git mv tests/test_session_composite_cascade_delete_225b.py tests/backend/sessions/test_session_composite_cascade_delete.py
git mv tests/test_session_composite_cascade_end_225b.py tests/backend/sessions/test_session_composite_cascade_end.py
git mv tests/test_session_patch_fields_parity_162.py tests/backend/sessions/test_session_patch_fields_parity.py
git mv tests/test_session_tasks_endpoints_105.py tests/backend/sessions/test_session_tasks_endpoints.py
git mv tests/test_turn_attachments_388.py tests/backend/sessions/test_turn_attachments.py
git mv tests/test_turn_attachments_446.py tests/backend/sessions/test_attachments_by_reference.py
git mv tests/test_turn_attachments_453.py tests/backend/sessions/test_selection_attachments.py
find tests -name __pycache__ -type d -prune -exec rm -r {} +
```

3. What names a moved file by its path, or by a file name that changed:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json')
export MOVED=$(mktemp)
git diff --cached -M100% --diff-filter=R --name-status -- tests | cut -f2,3 > "$MOVED"
test "$(wc -l < "$MOVED")" -eq 55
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

4. The folder of the fixtures, two folders up now:

```
perl -pi -e 's{Path\(__file__\)\.parent(?= / "fixtures)}{Path(__file__).parents[2]}' tests/backend/sessions/test_continue_from.py tests/backend/sessions/test_damage_inside_a_record.py
```

5. **`WORKING_AGREEMENT.md`**, the row of `FolderListing`. Old:

```
`tests/test_turn_attachments_*.py`
```

New:

```
`test_turn_attachments.py`, `test_attachments_by_reference.py` and `test_selection_attachments.py` in `tests/backend/sessions/`
```

6. The format of what changed, and the new files known to git:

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
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-945.txt" -'
```

- `test "$(git ls-files 'tests/backend/sessions/*.py' | wc -l)" -eq 55`
- `test "$(grep -hoE 'Path\(__file__\)[^ ]*' tests/backend/sessions/test_continue_from.py tests/backend/sessions/test_damage_inside_a_record.py | sort -u)" = "Path(__file__).parents[2]"`
- `sh -c '! git grep -nE "tests/test_(turn_attachments|language_shift|run_routes|session_patch_fields)" -- harness scripts WORKING_AGREEMENT.md ":(exclude)harness/fixtures" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'`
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
- `uv run --project . python -m pytest tests/backend/sessions -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 10: test folders mirror the package, and a file is named for the behavior it tests.

## done criteria

Every test of `backend/sessions/` stands in `tests/backend/sessions/` under a name that says what it tests.

## notes

Three files of turn attachments differed only in the number. One holds what any attachment does, one what goes by reference, one a selection.

`test_plain_folder_497.py` cannot lose its number alone: `test_plain_folder.py` is the test of `Sessions`, which card 953 moves. This one creates a session over HTTP, and says so.

`test_server_session_410_after_end.py` names the status 410, not a sprint.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One folder filled, with what names its files: one concept.
