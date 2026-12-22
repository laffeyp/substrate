---
id: 202
status: pending
phase: 6
pass_kind: docs
---

# Sprint 202 — the api page cross-references match pass-6 code

## scope

`docs/api.md` drops leftover mentions of `append_at_rest`, external injection doors, embedded Producer wording, and old projection folds where prior cards left them.

## prerequisites

- 201

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/api.md`, as card 201 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No new API surface; wording only.

## artifact contract

### Files created

- none

### Files modified

- `docs/api.md`

### Edits

1. **`### \`Event\``** — in the `producer` field sentence, replace `` (`None` for a runtime-emitted event, and for an external event appended through a door above) `` with `` (`None` for a runtime-emitted event, and for an event an input Producer records from outside the topology) ``.

2. **`### \`ProducerFailed\``** — replace `` `inner_run_id` the failed inner run of an Embedded Producer `` with `` `inner_run_id` the failed inner run of a `topology_producer` ``.

3. **`### \`SegmentDamagedError\``** — replace `` and `append_input` and `append_at_rest` for the open segment `` with `` and `append_input` for the open segment ``.

4. **`### \`view_at\``** — delete the sentence `` A projection of the old form is folded into as it is. ``

5. **`### \`narrate\``** — leave `InjectionApplied` in the parenthetical. `record/projections/narration.py` still elides it; `event/lifecycle.py` still defines the Struct. Pass 6 does not remove this kind.

### Content assertions

```
git grep -n 'append_at_rest\|door above\|Embedded Producer\|projection of the old form' docs/api.md
```

returns exit 1. `InjectionApplied` remains.

### Command exit codes

- none (Markdown only)

## done criteria

A single grep finds no stale path names on the api page.

## notes

Final card of the docs-api-forms group for `docs/api.md`.

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; design canon included if UI-touching; SDK bridge mappings referenced if LLM-integration.
- [x] Signal contract's `Emits` list references only tags in `signals/0.1.json`.
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] If `pass_kind: functional` or `observation`: observation contract is present.
- [x] Sprint sweet spot honored: ≤2 files modified, one concept. (If not, split into a chain.)