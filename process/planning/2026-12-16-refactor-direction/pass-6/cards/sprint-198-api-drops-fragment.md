---
id: 198
status: pending
phase: 6
pass_kind: docs
---

# Sprint 198 — the api page drops Fragment

## scope

`docs/api.md` removes the `Fragment` type from Supporting types; composition uses `Topology(includes=...)` only.

## prerequisites

- 197

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/api.md`, as card 197 leaves it
- `src/substrate/__init__.py`, as card 040 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `Join` and `includes` documentation elsewhere stays.

## artifact contract

### Files created

- none

### Files modified

- `docs/api.md`

### Edits

Delete the entire subsection **`### \`Fragment\``** (signature block and deprecated paragraph).

### Content assertions

```
git grep -n 'Fragment\|as_fragment' docs/api.md
```

returns exit 1.

### Command exit codes

- none (Markdown only)

## done criteria

The public API page names no Fragment type.

## notes

-

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; design canon included if UI-touching; SDK bridge mappings referenced if LLM-integration.
- [x] Signal contract's `Emits` list references only tags in `signals/0.1.json`.
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] If `pass_kind: functional` or `observation`: observation contract is present.
- [x] Sprint sweet spot honored: ≤2 files modified, one concept. (If not, split into a chain.)