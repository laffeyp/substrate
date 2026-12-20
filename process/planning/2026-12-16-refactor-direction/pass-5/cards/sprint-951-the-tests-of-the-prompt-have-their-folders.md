---
id: 951
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 951 — the tests of the prompt have their folders

*Committed in substrate-ui.*

## scope

The 46 files that test `topologies/session/prompt_assembly/` go to the folder of the same name under `tests/topologies/session/`: 37 to its top, seven to `guidance_bundles/`, two to `model_skills/`. They come from `prompts/`, `bundles/`, `skills/` and `session/` of `tests/orchestration/`. Only paths change.

## prerequisites

- 941, 942, 943

## context_files

- `../standards/python-form.md`, rule 10
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-layout.md`, "The map", the three folders of `prompt_assembly/`
- `tests/orchestration/prompts/test_fragment_source_failure.py`, `test_guidance_texts_are_generic.py`, `tests/orchestration/bundles/test_standard_bundle.py`, `tests/orchestration/skills/test_skill_arguments.py`, the lines with `__file__`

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

- `tests/topologies/session/prompt_assembly/`, 46 files with its two folders, by `git mv`

### Files modified

- by commands: four of the moved tests, `scripts/checks/baselines/names.json`, and what else names a moved file

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything moves:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-951.txt"
test -s "${TMPDIR:-/tmp}/tests-before-951.txt"
```

2. The moves:

```
mkdir -p tests/topologies/session/prompt_assembly/guidance_bundles tests/topologies/session/prompt_assembly/model_skills
git mv tests/orchestration/prompts/test_changes_reach_next_prompt.py tests/orchestration/prompts/test_compaction_clearing.py tests/orchestration/prompts/test_compaction_counts_the_tools.py tests/orchestration/prompts/test_compaction_follows_the_window.py tests/orchestration/prompts/test_compaction_real_drivers.py tests/orchestration/prompts/test_continued_as_history.py tests/orchestration/prompts/test_continued_session_source.py tests/topologies/session/prompt_assembly/
git mv tests/orchestration/prompts/test_defect_model_named_by_command.py tests/topologies/session/prompt_assembly/test_model_named_by_command.py
git mv tests/orchestration/prompts/test_environment_baseline.py tests/orchestration/prompts/test_fragment_source_failure.py tests/orchestration/prompts/test_guidance_mid_session.py tests/orchestration/prompts/test_guidance_texts_are_generic.py tests/orchestration/prompts/test_history_by_reference.py tests/orchestration/prompts/test_length_tone_controls.py tests/orchestration/prompts/test_length_tone_real_model.py tests/orchestration/prompts/test_memory.py tests/orchestration/prompts/test_old_continuation_as_history.py tests/topologies/session/prompt_assembly/
git mv tests/orchestration/prompts/test_prompt_built_once.py tests/orchestration/prompts/test_prompt_composition_real_model.py tests/orchestration/prompts/test_prompt_fragment_bundle.py tests/orchestration/prompts/test_prompt_fragment_interrupt.py tests/orchestration/prompts/test_prompt_fragment_parent_context.py tests/orchestration/prompts/test_prompt_fragment_role.py tests/orchestration/prompts/test_prompt_fragment_tools_suite.py tests/orchestration/prompts/test_prompt_window.py tests/topologies/session/prompt_assembly/
git mv tests/orchestration/prompts/test_reminder_line_and_session_changed.py tests/orchestration/prompts/test_role_prompt_resolver.py tests/orchestration/prompts/test_seed_alone_exceeds.py tests/orchestration/prompts/test_session_compaction_real_model.py tests/orchestration/prompts/test_session_open_fragments.py tests/orchestration/prompts/test_system_channel.py tests/orchestration/prompts/test_token_scale.py tests/orchestration/prompts/test_tool_outputs_sent_once.py tests/orchestration/prompts/test_transcript_final_once.py tests/topologies/session/prompt_assembly/
git mv tests/orchestration/session/test_attachments.py tests/orchestration/session/test_handoff_control.py tests/orchestration/session/test_record_shapes_both_read.py tests/topologies/session/prompt_assembly/
git mv tests/orchestration/bundles/test_bundle_listing.py tests/orchestration/bundles/test_bundles.py tests/orchestration/bundles/test_guidance_levels.py tests/orchestration/bundles/test_shipped_bundles.py tests/orchestration/bundles/test_standard_bundle.py tests/orchestration/bundles/test_template_interpolation.py tests/orchestration/bundles/test_wizard_templates.py tests/topologies/session/prompt_assembly/guidance_bundles/
git mv tests/orchestration/skills/test_dellm.py tests/orchestration/skills/test_skill_arguments.py tests/topologies/session/prompt_assembly/model_skills/
find tests -name __pycache__ -type d -prune -exec rm -r {} +
find tests -type d -empty -delete
```

3. What names a moved file by its path, or by a file name that changed:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json')
export MOVED=$(mktemp)
git diff --cached -M100% --diff-filter=R --name-status -- tests | cut -f2,3 > "$MOVED"
test "$(wc -l < "$MOVED")" -eq 46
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

4. The places a test works out from its own. `tests/` is three folders up from `prompt_assembly/` and four from the folders in it; the root is one further:

```
perl -pi -e 's{(Path\(__file__\)\.resolve\(\))\.parents\[2\](?= / "fixtures")}{$1.parents[3]}' tests/topologies/session/prompt_assembly/test_fragment_source_failure.py
perl -pi -e 's{(Path\(__file__\)\.resolve\(\))\.parents\[3\](?= / "topologies")}{$1.parents[4]}' tests/topologies/session/prompt_assembly/test_guidance_texts_are_generic.py
perl -pi -e 's{(Path\(__file__\)(?:\.resolve\(\))?)\.parents\[2\](?= / "fixtures")}{$1.parents[4]}' tests/topologies/session/prompt_assembly/guidance_bundles/test_standard_bundle.py tests/topologies/session/prompt_assembly/model_skills/test_skill_arguments.py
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
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-951.txt" -'
```

- `test "$(git ls-files 'tests/topologies/session/prompt_assembly/*.py' | wc -l)" -eq 46`
- Each of the four places is a folder or holds one:

```
uv run --project . python - <<'PY'
import re
from pathlib import Path

folder = Path("tests/topologies/session/prompt_assembly").resolve()
for name, up, inside in (
    ("test_fragment_source_failure.py", 3, "fixtures/characterization"),
    ("test_guidance_texts_are_generic.py", 4, "topologies/session"),
    ("guidance_bundles/test_standard_bundle.py", 4, "fixtures/heads"),
    ("model_skills/test_skill_arguments.py", 4, "fixtures/tool_args"),
):
    test = folder / name
    assert re.findall(r"parents\[(\d)\]", test.read_text()) == [str(up)], name
    assert (test.parents[up] / inside).is_dir(), name
PY
```

- `test "$(git ls-files tests/orchestration/prompts tests/orchestration/bundles tests/orchestration/skills | xargs -n1 basename | tr '\n' ' ')" = "test_bundle_style_stack.py test_compaction_vocabulary.py test_harness_prompt_measured.py test_prompt_vocabulary.py test_turn_counted_once.py "`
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
- `uv run --project . python -m pytest tests/topologies/session/prompt_assembly -q -p no:cacheprovider -m "not realmodel"` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 10: test folders mirror the package, with its folders inside folders.

## done criteria

Every test of the prompt, its bundles and its skills stands in the folder of what it checks.

## notes

Five files stay behind in the old folders. They check the views, the events or the fold of old fragments, and cards 954 and 955 move them.

The tests with a live model are collected and not run. They run at the close, as `RUNBOOK.md` says, "With a real model".

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One folder of the package mirrored: one concept.
