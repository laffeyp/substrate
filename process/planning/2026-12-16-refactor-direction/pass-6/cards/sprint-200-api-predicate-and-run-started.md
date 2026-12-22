---
id: 200
status: pending
phase: 6
pass_kind: docs
---

# Sprint 200 — the api page drops callable Predicate and RunStarted baseline

## scope

`docs/api.md` documents `Predicate` as the class only and `RunStarted` without a `baseline` field, matching `src/substrate/event/lifecycle.py` after pass 6.

## prerequisites

- 199

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/api.md`, as card 199 leaves it
- `src/substrate/event/lifecycle.py`, class `RunStarted`
- `src/substrate/predicate/predicate.py`, class `Predicate`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A record that still stores `baseline` on disk remains readable; the doc does not claim the field is written on new runs.

## artifact contract

### Files created

- none

### Files modified

- `docs/api.md`

### Edits

**`### \`Predicate\``** — delete the paragraph that begins `Deprecated: a bare function`.

**`### \`RunStarted\``** — signature block. Old:

```python
RunStarted(run_id, topology, baseline, config, name=UNSET, previous_run_id=UNSET)
```

New:

```python
RunStarted(run_id, topology, config, name=UNSET, previous_run_id=UNSET)
```

Replace the payload sentence with:

```markdown
The payload of the first frame of a run: its id, the recorded topology manifest, config, the name it was started under and, for a run that follows another on the same record, `previous_run_id`. Older records may still carry `baseline`; readers accept it and session code may read it from `SessionStarted` or a legacy `RunStarted`.
```

### Content assertions

```
git grep -n 'bare function as a Trigger' docs/api.md
```

returns exit 1.

```
git grep -n 'RunStarted(run_id, topology, config' docs/api.md
```

returns exit 0.

### Command exit codes

- none (Markdown only)

## done criteria

Predicate and RunStarted match the Struct definitions builders see.

## notes

`SessionStarted.baseline` is app/session vocabulary; not added to this page unless in `substrate.__all__`.

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; design canon included if UI-touching; SDK bridge mappings referenced if LLM-integration.
- [x] Signal contract's `Emits` list references only tags in `signals/0.1.json`.
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] If `pass_kind: functional` or `observation`: observation contract is present.
- [x] Sprint sweet spot honored: ≤2 files modified, one concept. (If not, split into a chain.)