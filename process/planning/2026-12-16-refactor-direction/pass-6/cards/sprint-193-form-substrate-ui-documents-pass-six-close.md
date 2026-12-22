---
id: 193
status: pending
phase: 6
pass_kind: docs
---

# Sprint 193 — the substrate-ui form records pass 6 on substrate

## scope

`FORM-substrate-ui.md` under "What pass 6 changes" records that the app still holds `Runtime.run` on a live first run and names no substrate deprecated form the pass removes elsewhere.

## prerequisites

- 024 (src block ends at 024)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-6/T0.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No Python tree line changes; substrate-ui layout is unchanged in pass 6.

## artifact contract

### Files created

- none

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`

### Edits

**"What pass 6 changes"** (section at line 316). Replace the section body with:

```markdown
No folder of this tree moves. Pass 6 is a substrate pass: the fourteen deprecated modules and the old public names go in `substrate` only. The app already calls `append_input`, `Runtime.resume_with`, and `Runtime.start_producer` for outside events (`FORM-substrate-ui.md`, "Input from outside"). It still calls `Runtime.run` on a `Runtime` it holds to reach a live first run (`dispatcher.py`, `run_table.py`, `one_shot_runs.py`; `pass-6/T0.md`). No card of pass 6 changes substrate-ui production code unless a parallel substrate change forces an import path update; none is listed in `pass-6/CHUNKS.md` for pass 6. `process/` and `_deprecated/` are history.
```

Leave the **"What goes"** section below it unchanged.

### Content assertions

```
git grep -n 'Runtime.run.*hold' process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md
```

returns exit 0.

```
sh -c 'git grep -n append_at_rest -- process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md | grep -v "What pass 5" | grep -v append_input'
```

returns exit 1 (`grep -v` on the pipe, not a second `git grep`). The "Input from outside" table may still name `append_at_rest` on the same line as `append_input`; that line is dropped by `grep -v append_input`.

### Command exit codes

- none (Markdown only)

## done criteria

The ui form states pass-6 scope without asking the app to drop `Runtime.run` on a held instance.

## notes

Substrate-ui cards 221–250 record the eight files G0 lists; they need no deprecated-form removal per `T0.md`.

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; design canon included if UI-touching; SDK bridge mappings referenced if LLM-integration.
- [x] Signal contract's `Emits` list references only tags in `signals/0.1.json`.
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] If `pass_kind: functional` or `observation`: observation contract is present.
- [x] Sprint sweet spot honored: ≤2 files modified, one concept. (If not, split into a chain.)