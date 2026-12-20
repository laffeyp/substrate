---
id: 680
status: pending
phase: 5
pass_kind: docs
---

# Sprint 680 — the daemon's forms say who takes them

## scope

In substrate-ui, the opening text of `electron/service_host/daemon_forms.ts` says what the module holds and who takes it. Today it names `files.ts` as the home of the watch and the read group, which the cards before this one move.

## prerequisites

- 670 (the last module that takes a form from it)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `electron/service_host/daemon_forms.ts`

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- No line of code changes.

## artifact contract

### Files created

- none

### Files modified

- `electron/service_host/daemon_forms.ts`

### Edits

Lines 3–20, the opening text under the two licence lines. Old:

```ts
// electron/service_host/daemon_forms.ts
// Sprint 714 (connection refactor, stage 5): what the file service's route groups share, the
// daemon's own forms.
//
// `server.py` answers the file routes with Python: its `Path.resolve`, its `sorted` over strings,
// its `st_mtime` float and its `msgspec.json.encode`. The service host answers the same routes with
// the same bytes, so each group (`files.ts`: the watch and the read group; `listing.ts`: list and
// find; `git.ts`: diff; later cards: search, write) takes these forms from here and none writes its
// own copy. The module imports nothing from the others, so each can import it.
//
// Sprint 715 (the diff group) added what git.ts and files.ts both need: the file API's text
// decoding (`decode_any`, moved from files.ts, which imports git.ts and so could not be imported by
// it), Python's `splitlines` and `strip`, and the refusal a group raises for a form it does not
// read as Python does (`Unsupported`, which listing.ts had as its own).
//
// Sprint 717 (the write group) added the daemon's JSON body reader (`readJsonBody`,
// `read_json_body`), moved from search.ts, which reads a search's body and a replace's, and which
// the save's body is read by as well.
```

New:

```ts
// The daemon's own forms, which every group of the file service answers in.
//
// The daemon answers the file routes with Python: its `Path.resolve`, its `sorted` over strings,
// its `st_mtime` float, its `msgspec.json.encode`, its text decoding, its `splitlines` and `strip`,
// and its reading of a JSON body. The service host answers the same routes with the same bytes, so
// each group takes these forms from here and none writes its own copy. The module imports nothing
// from the others, so each can import it.
//
// `Unsupported` is the refusal a group raises for a form it cannot show it reads as Python does.
// The request is then the daemon's.
```

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/service_host/daemon_forms.ts | sed -n "22,\$p") <(sed -n "/^import { isUtf8 }/,\$p" electron/service_host/daemon_forms.ts)'`
- `sh -c '! grep -nE "files\.ts|Sprint" electron/service_host/daemon_forms.ts'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx prettier --check electron/service_host/daemon_forms.ts` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check electron/service_host/daemon_forms.ts` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 8: the text says what the module is, with no history.

## done criteria

The text names no module that has moved, and the code is as it was.

## notes

`git.ts`, `listing.ts`, `main.ts`, `py_regex.ts` and `write.ts` name no moved piece in their opening text, and do not change.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
