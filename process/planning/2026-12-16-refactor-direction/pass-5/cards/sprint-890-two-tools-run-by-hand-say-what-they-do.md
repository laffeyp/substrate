---
id: 890
status: pending
phase: 5
pass_kind: docs
---

# Sprint 890 — two tools run by hand say what they do

*Committed in substrate-ui.*

## scope

`mutate_changed.sh` and `render_design_frames.ts` open with a description of what they do and how they are run, without the history of it, and hold no other comment. No command of either changes.

## prerequisites

- 416, 821, 851, 852 (change the two files)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/checks/mutate_changed.sh`, as card 852 leaves it
- `scripts/generate/render_design_frames.ts`, as card 851 leaves it
- `WORKING_AGREEMENT.md`, "Comments" and "Mutation testing"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No line of code changes in either file.

## artifact contract

### Files created

- none

### Files modified

- `scripts/checks/mutate_changed.sh`
- `scripts/generate/render_design_frames.ts`

### Edits

1. **`scripts/checks/mutate_changed.sh`**. The comment lines between the second license line and `set -euo pipefail`, whole. New:

```bash
# Runs mutation tests over the files this branch changed against origin/main.
#
# Usage: bash scripts/checks/mutate_changed.sh
#
# A mutation tester changes the code in small ways and checks that some test fails. A mutant that
# survives marks code the tests run and do not check. This takes too long for a commit hook or CI, so
# it is run by hand.
#
# A file counts as changed when it differs in a commit since the merge base, in the index or in the
# working tree, or is untracked and not ignored.
#
# TypeScript: the files under src/renderer/, without specs and generated files, through StrykerJS
# (stryker.config.json) and the specs of the window. Prints the survivors and a table of scores.
#
# Python: the modules at the root and the scripts, without signals_gen.py, through mutmut 3
# (setup.cfg) and the pytest suite. Prints the results by status and shows each survivor. mutmut
# changes the bodies of functions alone, so a module without one has no mutants, which is reported
# and is no failure. server.py is passed over: mutmut would write it out at about a million lines.
```

Every comment line below `set -euo pipefail` goes: the two above `changed_paths`, the two above `mutate_arg`, the two above `mod=`, the three above `run_log=` and the two above `prefixes=`.

2. **`scripts/generate/render_design_frames.ts`**. The comment lines below the second license line, whole. New:

```ts
// Writes frames of the design sheet as PNGs, to be read beside a screenshot of the window.
//
//   npx tsx scripts/generate/render_design_frames.ts <sheet.html> 24a 24h 16c
//
// Each frame goes to runs/design/sheet-v11/<id>.png at device scale 1, the size it is drawn at: a
// window's frame is 1282 pixels wide, and small enough to open.
```

### Content assertions

- No line but a comment changes:

```
sh -c '! git diff -U0 -- scripts/checks/mutate_changed.sh | grep -E "^[-+] *[^-+# ]"'
sh -c '! git diff -U0 -- scripts/generate/render_design_frames.ts | grep -E "^[-+][^-+/]"'
```

- `sh -c 'test "$(sed "1,/^set -euo pipefail/d" scripts/checks/mutate_changed.sh | grep -cE "^ *#")" -eq 0'`
- `sh -c '! grep -nEi "sprint|addendum|track 2" scripts/checks/mutate_changed.sh scripts/generate/render_design_frames.ts'`

### Command exit codes

- `bash -n scripts/checks/mutate_changed.sh` returns 0
- `uvx pre-commit@4.7.0 run shellcheck --files scripts/checks/mutate_changed.sh` returns 0
- `npx tsc -p scripts` returns 0
- `npx eslint scripts/generate/render_design_frames.ts` returns 0
- `npx prettier --check scripts/generate/render_design_frames.ts` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/generate/render_design_frames.ts` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 8: the description of a script is its usage, and holds no sprint, plan or review.

## done criteria

Both files open with one description, and no line of code differs.

## notes

The old text gave Google's practice as the reason the tool is no part of CI, and cited the mutmut documentation for how a mutant is named. `WORKING_AGREEMENT.md`, "Mutation testing", holds both tools' sources.

The code of both files was read against rules 11 to 21 in their shell and TypeScript form and needs no change: each function does one job, and each refusal names what is wrong.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
