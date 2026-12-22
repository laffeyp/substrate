---
id: 197
status: pending
phase: 6
pass_kind: docs
---

# Sprint 197 — the api page keeps topology_producer only for inner runs

## scope

`docs/api.md` removes `Embedded`, `EmbeddedInput` and `embedded_substrate` from the Composition section; `topology_producer` and `Export` stay.

## prerequisites

- 196

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/api.md`, as card 196 leaves it
- `src/substrate/producer/topology_producer.py`
- `src/substrate/__init__.py`, as card 040 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `topology_producer` and `Export` subsections are unchanged except imports of `EmbeddedRunFailedError` wording in card 202.

## artifact contract

### Files created

- none

### Files modified

- `docs/api.md`

### Edits

Under **Composition**, delete from **`### \`Embedded\``** through the end of **`### \`embedded_substrate\``** (inclusive). Keep **`### \`input_producer\``**, **`### \`topology_producer\``**, and **`### \`Export\``**.

### Content assertions

```
git grep -n 'Embedded\.of\|EmbeddedInput\|embedded_substrate\|^### `Embedded`' docs/api.md
```

returns exit 1.

```
git grep -n '^### `topology_producer`' docs/api.md
```

returns exit 0.

### Command exit codes

- none (Markdown only)

## done criteria

Composition documents only `topology_producer` for an inner topology as Producer.

## notes

Existing parts: `topology_producer`, `Export` (`rule 12`).

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; design canon included if UI-touching; SDK bridge mappings referenced if LLM-integration.
- [x] Signal contract's `Emits` list references only tags in `signals/0.1.json`.
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] If `pass_kind: functional` or `observation`: observation contract is present.
- [x] Sprint sweet spot honored: ≤2 files modified, one concept. (If not, split into a chain.)