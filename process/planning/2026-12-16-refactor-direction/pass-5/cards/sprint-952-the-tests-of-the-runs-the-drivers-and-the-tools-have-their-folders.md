---
id: 952
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 952 — the tests of the runs, the drivers and the tools have their folders

*Committed in substrate-ui.*

## scope

Four folders of `topologies/session/` get their folder of tests: `build_and_review_runs/` with 11 files, `child_session_delegation/` with eight, `model_drivers/` with 20 and its own `conftest.py` among them, and `session_tools/` with six beside the one card 943 put there. Only paths change.

## prerequisites

- 941, 942, 943
- 947 (leaves `test_runs_in_their_windows.py` alone in its folder)

## context_files

- `../standards/python-form.md`, rule 10
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-layout.md`, "The map", the four folders
- `tests/orchestration/drivers/conftest.py`
- `tests/orchestration/session_runs/test_run_build_review_arguments.py`, `tests/orchestration/tools/test_substrate_tool_arguments.py`, `tests/orchestration/mcp_channel/test_mcp_channel.py`, `tests/orchestration/drivers/test_harness_driver_profiles.py`, `tests/orchestration/delegation/test_delegate_failures.py`, the lines with `__file__`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name, and each keeps its limit: `topologies` is in `LIMITED_FOLDERS`. Two files from the top of `tests/` get it; their slowest test takes half a second (the deck).
- The fixtures `versions`, `probe` and `responders` stand beside the tests that take them.
- No line of a test changes but one that names a test by its path, and those that work out a place from the test's own.
- Every file name is unique in `tests/`.
- History does not change: the list is in card 941.

## artifact contract

### Files created

- the four folders under `tests/topologies/session/`, 45 files, by `git mv`

### Files modified

- by commands: five of the moved tests, `scripts/checks/baselines/names.json`, `WORKING_AGREEMENT.md`

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything moves:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-952.txt"
test -s "${TMPDIR:-/tmp}/tests-before-952.txt"
```

2. The moves:

```
mkdir -p tests/topologies/session/build_and_review_runs tests/topologies/session/child_session_delegation tests/topologies/session/model_drivers tests/topologies/session/session_tools
git mv tests/orchestration/session_runs/test_build.py tests/orchestration/session_runs/test_callers_hold.py tests/orchestration/session_runs/test_review.py tests/orchestration/session_runs/test_run_build_review_arguments.py tests/orchestration/session_runs/test_run_session.py tests/orchestration/session_runs/test_run_table_ownership.py tests/orchestration/session_runs/test_tools_say_what_comes_next.py tests/orchestration/stopping/test_runs_in_their_windows.py tests/topologies/session/build_and_review_runs/
git mv tests/orchestration/session_runs/test_defect_held_run_predicate_budget.py tests/topologies/session/build_and_review_runs/test_held_run_predicate_budget.py
git mv tests/orchestration/session/test_defect_run_report_git_failure.py tests/topologies/session/build_and_review_runs/test_run_report_git_failure.py
git mv tests/test_app_cli_folder_115.py tests/topologies/session/build_and_review_runs/test_app_cli_folder.py
git mv tests/orchestration/delegation/test_delegate_arguments.py tests/orchestration/delegation/test_delegate_child_session.py tests/orchestration/delegation/test_delegate_failures.py tests/orchestration/delegation/test_delegate_reaches_an_ended_or_vanished_session.py tests/orchestration/delegation/test_delegate_schema.py tests/orchestration/delegation/test_delegate_standing_real_model.py tests/orchestration/delegation/test_delegate_to_named_session.py tests/orchestration/delegation/test_delegate_via_standing_session.py tests/topologies/session/child_session_delegation/
git mv tests/orchestration/drivers/conftest.py tests/orchestration/drivers/test_cli_reasoning_argv.py tests/orchestration/drivers/test_command_line_context_tokens.py tests/orchestration/drivers/test_context_tokens_cache.py tests/orchestration/drivers/test_context_tokens_lookup_real_model.py tests/orchestration/drivers/test_context_window.py tests/orchestration/drivers/test_driver_effort_and_cache.py tests/orchestration/drivers/test_harness_driver_profiles.py tests/orchestration/drivers/test_harness_driver_streams.py tests/orchestration/drivers/test_model_classes.py tests/orchestration/drivers/test_ollama_probe_failure_report.py tests/orchestration/drivers/test_ollama_probe_one_request.py tests/orchestration/drivers/test_ollama_reasoning_request.py tests/orchestration/drivers/test_roster_discovery.py tests/orchestration/drivers/test_roster_reasoning_levels.py tests/topologies/session/model_drivers/
git mv tests/orchestration/mcp_channel/test_mcp_channel.py tests/orchestration/session/test_driver_call_outcomes.py tests/orchestration/session/test_model_thinking.py tests/orchestration/session/test_respond_streaming_frames.py tests/topologies/session/model_drivers/
git mv tests/orchestration/mcp_channel/test_defect_closed_loop.py tests/topologies/session/model_drivers/test_mcp_closed_loop.py
git mv tests/orchestration/tools/test_count_arguments.py tests/orchestration/tools/test_list_tools.py tests/orchestration/tools/test_run_topology.py tests/orchestration/tools/test_substrate_tool_arguments.py tests/orchestration/tools/test_substrate_tools_comprehension_real_model.py tests/topologies/session/session_tools/
git mv tests/test_background_tasks_daemon_103.py tests/topologies/session/session_tools/test_background_task_tools.py
find tests -name __pycache__ -type d -prune -exec rm -r {} +
find tests -type d -empty -delete
```

3. What names a moved file by its path, or by a file name that changed:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json')
export MOVED=$(mktemp)
git diff --cached -M100% --diff-filter=R --name-status -- tests | cut -f2,3 > "$MOVED"
test "$(wc -l < "$MOVED")" -eq 45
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
perl -0777 -pi -e 's{(Path\(__file__\)\.resolve\(\))\.parents\[2\](?=\s*/ "fixtures")}{$1.parents[3]}g' tests/topologies/session/build_and_review_runs/test_run_build_review_arguments.py tests/topologies/session/child_session_delegation/test_delegate_failures.py tests/topologies/session/model_drivers/test_mcp_channel.py tests/topologies/session/session_tools/test_substrate_tool_arguments.py
perl -pi -e 's{^(ROOT = Path\(__file__\)\.resolve\(\))\.parents\[3\]}{$1.parents[4]}' tests/topologies/session/model_drivers/test_harness_driver_profiles.py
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
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-952.txt" -'
```

- The folders hold 11, eight, 20 and seven files:

```
sh -c 'cd tests/topologies/session && test "$(git ls-files "build_and_review_runs/*.py" | wc -l)" -eq 11 && test "$(git ls-files "child_session_delegation/*.py" | wc -l)" -eq 8 && test "$(git ls-files "model_drivers/*.py" | wc -l)" -eq 20 && test "$(git ls-files "session_tools/*.py" | wc -l)" -eq 7'
```

- No moved test counts its place as before: `sh -c '! git grep -nE "Path\(__file__\)\.resolve\(\)\.parents\[2\]" -- tests/topologies/session/build_and_review_runs tests/topologies/session/child_session_delegation tests/topologies/session/model_drivers tests/topologies/session/session_tools'`
- `grep -qF 'ROOT = Path(__file__).resolve().parents[4]' tests/topologies/session/model_drivers/test_harness_driver_profiles.py`
- `test -z "$(git ls-files tests/orchestration/drivers tests/orchestration/mcp_channel tests/orchestration/tools tests/orchestration/stopping)"`
- `sh -c '! git grep -n "tests/orchestration/drivers" -- WORKING_AGREEMENT.md scripts harness | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'`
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
- `uv run --project . python -m pytest tests/topologies/session/build_and_review_runs tests/topologies/session/child_session_delegation tests/topologies/session/model_drivers tests/topologies/session/session_tools -q -p no:cacheprovider -m "not realmodel"` returns 0

## observation contract

None; the card changes no behavior. `test_harness_driver_profiles.py` counts the files of each folder that ships, and fails when its root is wrong.

## rules

- 10: test folders mirror the package. The MCP channel is a module of `model_drivers/`, and its tests go there.

## done criteria

The tests of the runs, of delegation, of the drivers and of the session's tools stand each in the folder of what they check.

## notes

`../substrate/process/planning/2026-12-16-refactor-direction/RUNBOOK.md`, "With a real model", starts `tests/orchestration/drivers/test_harness_driver_profiles.py` and two tests that card 951 moves. It is in the other repository and is a document of the pass. The deck gives the new paths.

`test_app_cli_folder.py` and `test_runs_in_their_windows.py` check runs of a session first and runs of an application after. They stand with the first, and the deck lists them for the next writers to cut.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Files moved to the folders of what they test: one concept.
