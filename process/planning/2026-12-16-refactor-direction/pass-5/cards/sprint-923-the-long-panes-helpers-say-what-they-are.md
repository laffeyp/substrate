---
id: 923
status: pending
phase: 5
pass_kind: docs
---

# Sprint 923 — the helpers of the long pane say what they are

*Committed in substrate-ui.*

## scope

The descriptions at the top of `harness/library/long_pane_views.ts` and `harness/library/long_session_fixture.ts` say what each module does and tell no history. No line of code changes.

## prerequisites

- 876

## context_files

- `../standards/python-form.md`, rule 8
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/library/long_pane_views.ts`
- `harness/library/long_session_fixture.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the description changes in each file. The text `gate 523` and the number 523, which the fixture writes into its files, are code and stay.

## artifact contract

### Files created

- none

### Files modified

- `harness/library/long_pane_views.ts`
- `harness/library/long_session_fixture.ts`

### Edits

In each file the comment below the two license lines goes, whole, down to the first empty line, and the new one takes its place.

1. **`harness/library/long_pane_views.ts`**, lines 3–15. New:

```ts
// The views that read a focused pane's whole record, opened and closed, for the frame profile
// (harness/shakeout/fold_frame_profile.ts) and the drawing-thread gate
// (harness/shakeout/drawing_thread_free.ts). Each is opened on a long pane and measured with the
// pane streaming:
//   meta-down        the meta view's stream lens, rows down (⌘M)
//   meta-side        the stream lens and the side graph
//   editor           the editor view: its follow effect, the files column and the inspector's
//                    column
//   editor-activity  the editor's left column on its activity tab
//   editor-inspector the inspector on a file the record touched (sample.py of the long-session
//                    fixture)
// `openView` returns when the view has drawn; `closeView` leaves it.
```

2. **`harness/library/long_session_fixture.ts`**, lines 3–5. New:

```ts
// The fixtures of a long session: a hand-written Claude Code session file and a deterministic
// tool-call script that together produce a record of 20,000+ envelopes, one call streaming 10,000+
// ToolProgress chunks totalling at least 2 MB.
```

### Content assertions

- `sh -c '! grep -nEi "sprint|cards? [0-9]" harness/library/long_pane_views.ts harness/library/long_session_fixture.ts'`
- `sh -c 'test "$(grep -c "523" harness/library/long_session_fixture.ts)" -eq 2'`

### Command exit codes

Each returns 0:

- `uv run --project . python scripts/checks/check_code_unchanged.py HEAD`, before the commit
- `npm run typecheck`
- `npx tsc -p harness`
- `npx eslint harness/library/long_pane_views.ts harness/library/long_session_fixture.ts`
- `npx prettier --check harness/library/long_pane_views.ts harness/library/long_session_fixture.ts`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/library/long_pane_views.ts harness/library/long_session_fixture.ts`
- `uv run --project . python scripts/checks/check_gate_index.py`

## observation contract

None; no code changes, and `check_code_unchanged.py` proves it.

## rules

- 8: one description of what the module does, with no sprint.

## done criteria

Both descriptions are true of the code as it stands and name no sprint.

## notes

none

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
