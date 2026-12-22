---
id: 199
status: pending
phase: 6
pass_kind: docs
---

# Sprint 199 — the api page drops deprecated projection views

## scope

`docs/api.md` removes the deprecated projection classes `BufferView`, `KindBuffer`, `KindCount`, `PerKindLatest`, and `StartedCompletedCounts`; the `kind_*` and `producer_buffer` factories stay.

## prerequisites

- 198

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/api.md`, as card 198 leaves it
- `src/substrate/__init__.py`, as card 040 leaves it
- `src/substrate/view/standard.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `View` subsection keeps the one-object `make`/`fold` form only.

## artifact contract

### Files created

- none

### Files modified

- `docs/api.md`

### Edits

Under **Views**, delete the five subsections from **`### \`BufferView\``** through **`### \`StartedCompletedCounts\``** (each "Deprecated: use …" block).

In **`### \`View\``**, delete the paragraph that begins `Deprecated: a View without \`on\` and \`fold\``.

### Content assertions

```
git grep -n 'BufferView\|KindBuffer\|KindCount\|PerKindLatest\|StartedCompletedCounts' docs/api.md
```

returns exit 1.

```
git grep -n '^### `kind_buffer`' docs/api.md
```

returns exit 0.

### Command exit codes

- none (Markdown only)

## done criteria

Views on the api page match the standard factories only.

## notes

If card 040 still exports projection aliases for compatibility, the plan removes them from public names; the page lists `substrate.__all__` only (opening paragraph).

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; design canon included if UI-touching; SDK bridge mappings referenced if LLM-integration.
- [x] Signal contract's `Emits` list references only tags in `signals/0.1.json`.
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] If `pass_kind: functional` or `observation`: observation contract is present.
- [x] Sprint sweet spot honored: ≤2 files modified, one concept. (If not, split into a chain.)