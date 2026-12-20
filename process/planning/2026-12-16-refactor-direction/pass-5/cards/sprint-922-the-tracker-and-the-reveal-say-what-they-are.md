---
id: 922
status: pending
phase: 5
pass_kind: docs
---

# Sprint 922 — the request tracker and the reveal say what they are

*Committed in substrate-ui.*

## scope

The descriptions at the top of `harness/library/request_tracker.ts` and `harness/library/transcript_reveal.ts` say what each module does and tell no history. No line of code changes.

## prerequisites

- 821 (changes the paths these files name)
- 876

## context_files

- `../standards/python-form.md`, rule 8
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/library/request_tracker.ts`, `harness/library/transcript_reveal.ts`, as card 821 leaves them
- `harness/library/request_tracker_page_script.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the description changes in each file.

## artifact contract

### Files created

- none

### Files modified

- `harness/library/request_tracker.ts`
- `harness/library/transcript_reveal.ts`

### Edits

In each file the comment below the two license lines goes, whole, down to the first empty line, and the new one takes its place.

1. **`harness/library/request_tracker.ts`**. The old comment begins `// How it reads the requests (sprint 695).` and ends with the words ``(see `Network.unanswered`).`` New:

```ts
// The requests of a gate's windows, read into one list from two places.
//
// (1) The page's network: Playwright's request, response, finished and failed events for the
// window. They fire in the renderer, before Chromium's per-origin queue, so a request held in the
// queue is a request with no response. They carry the page itself, its `/assets/` chunks and a
// `fetch` the gate makes in the page.
//
// (2) The client boundary (`Network.watchClient`): every request and stream the window makes for
// itself runs in its window host, so Chromium sees none of them. The tracker reads them where the
// page hands them over: the methods on ElectronSubstrateClient's prototype (`fetchJson`,
// `streamRecord`, `streamRecordByPath`, which every pane's client shares) and the window link's
// port (`windowFetch` and `openWindowEvents` of src/renderer/transport/window_link.ts, whose only
// exit is `port.postMessage` and whose only entry is the port's messages).
//
// Each lands in the same `Tracked` list, with its sender (`page`, `pane N`, `window`), method,
// path, send time, first answer and settle time.
//
// A request the page makes before the window's port arrives waits in the window link's queue, and
// `postMessage` has not run for it. The page's module puts its observer on
// `window.__windowLinkObserver`. The tracker wraps its two methods, so a queued request is in the
// list from the call (`queued` true, its age counted from the call, as its deadline is) and says
// how it left: sent on the port, timed out or aborted.
//
// `reportTracker` waits, as long as a step waits for a read (READ_BOUND), for every request still
// without an answer. One that has none then is a held request, and the gate fails on a step that
// names it. A request in flight at the last step is not held, so the wait ends the moment the list
// is empty. A turn's POST is the one exclusion (see `Network.unanswered`).
```

2. **`harness/library/transcript_reveal.ts`**. The old comment begins `// Reveal transcript content as a person reading would (sprint 710).` and ends with the words `nothing there follows.` New:

```ts
// Reveal transcript content as a person reading would.
//
// Playwright's `scrollIntoViewIfNeeded` (and the scroll `click` and `screenshot` do first) sets
// `scrollTop` from the protocol, which is no input. The transcript stops following the bottom only
// on the person's input (`src/renderer/views/transcript/use_scroll_anchor.ts`): a scroll that comes
// from nowhere is put back where the mode says, the bottom while following. So a tool card revealed
// that way is out of view again at once, and its screenshot holds no ink.
//
// `revealByWheel` scrolls the way a person does: the pointer over the element's scroller, then
// wheel events, measuring where the element sits after each until it is in view. A wheel up
// releases the follow, so the view then stays where the wheel left it; a wheel down to the bottom
// follows again. An element already in view is left alone, so a following transcript that shows it
// is not scrolled. What a gate reveals outside a transcript (the editor's markdown view, a tree)
// keeps `scrollIntoViewIfNeeded`: nothing there follows.
```

### Content assertions

- `sh -c '! grep -nEi "sprint|cards? [0-9]" harness/library/request_tracker.ts harness/library/transcript_reveal.ts'`
- `sh -c 'test -e src/renderer/transport/window_link.ts && test -e src/renderer/views/transcript/use_scroll_anchor.ts'`
- `grep -q "__windowLinkObserver" src/renderer/transport/window_link.ts`

### Command exit codes

Each returns 0:

- `uv run --project . python scripts/checks/check_code_unchanged.py HEAD`, before the commit
- `npm run typecheck`
- `npx tsc -p harness`
- `npx eslint harness/library/request_tracker.ts harness/library/transcript_reveal.ts`
- `npx prettier --check harness/library/request_tracker.ts harness/library/transcript_reveal.ts`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/library/request_tracker.ts harness/library/transcript_reveal.ts`
- `uv run --project . python scripts/checks/check_gate_index.py`

## observation contract

None; no code changes, and `check_code_unchanged.py` proves it.

## rules

- 8: one description of what the module does, with no sprint, card or date.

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
