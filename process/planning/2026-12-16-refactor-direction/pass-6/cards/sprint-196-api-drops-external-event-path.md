---
id: 196
status: pending
phase: 6
pass_kind: docs
---

# Sprint 196 — the api page drops the external-event path

## scope

`docs/api.md` removes `ExternalEvent` and `append_at_rest`; `append_input` remains the documented way to write an outside event onto a record at rest.

## prerequisites

- 195

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/api.md`, as card 195 leaves it
- `src/substrate/topology/at_rest.py`, `append_input`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The `append_input` section and its behaviour text stay.

## artifact contract

### Files created

- none

### Files modified

- `docs/api.md`

### Edits

Delete the entire subsections **`### \`ExternalEvent\``** through the end of its entry paragraph, and **`### \`append_at_rest\``** through the end of that subsection (including its signature block and body).

### Content assertions

```
git grep -n 'ExternalEvent\|append_at_rest' docs/api.md
```

returns exit 1.

```
git grep -n '^### `append_input`' docs/api.md
```

returns exit 0.

### Command exit codes

- none (Markdown only)

## done criteria

No consumer-facing doc names the removed external-event machinery.

## notes

Cross-reference fixes in card 202 may still mention `append_input` only.

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; design canon included if UI-touching; SDK bridge mappings referenced if LLM-integration.
- [x] Signal contract's `Emits` list references only tags in `signals/0.1.json`.
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] If `pass_kind: functional` or `observation`: observation contract is present.
- [x] Sprint sweet spot honored: ≤2 files modified, one concept. (If not, split into a chain.)