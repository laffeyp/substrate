---
id: 201
status: pending
phase: 6
pass_kind: docs
---

# Sprint 201 — the api page lists only Error-suffixed exceptions

## scope

`docs/api.md` Errors section removes the deprecated alias headings without `Error` and keeps the `*Error` classes pass 6 still exports.

## prerequisites

- 200

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/api.md`, as card 200 leaves it
- `src/substrate/__init__.py`, as card 040 leaves it
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, nine names list

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `InnerRootRequiredError` and `EmbeddedRunFailedError` stay if the types remain; alias sections go.

## artifact contract

### Files created

- none

### Files modified

- `docs/api.md`

### Edits

In **Errors**, delete each subsection whose heading is a deprecated alias without the `Error` suffix:

- `### \`EmbeddedRunFailed\``
- `### \`InnerRootRequired\``
- `### \`ProducerNotFound\``
- `### \`SequenceOutOfRange\``
- `### \`UnsupportedFrameVersion\``

Each of those is only "`A deprecated alias of \`…Error\``"; remove the heading and its one line, leaving the `*Error` subsection that follows.

Update the opening sentence of **Errors** that lists types also a builtin subclasses from: remove "`InnerRootRequiredError`" duplicated logic if the alias line under `InnerRootRequired` went; keep "`InnerRootRequiredError` is also a `ValueError`" under the `InnerRootRequiredError` heading only.

### Content assertions

```
git grep -nP '^### `(EmbeddedRunFailed|InnerRootRequired|ProducerNotFound|SequenceOutOfRange|UnsupportedFrameVersion)`$' docs/api.md
```

returns exit 1.

```
git grep -n '^### `ProducerNotFoundError`' docs/api.md
```

returns exit 0.

### Command exit codes

- none (Markdown only)

## done criteria

Every error on the page is named with the `Error` suffix (rule 6).

## notes

Language-model errors (`ToolCancelled`, etc.) live in `substrate_language_models`; not on this page.

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; design canon included if UI-touching; SDK bridge mappings referenced if LLM-integration.
- [x] Signal contract's `Emits` list references only tags in `signals/0.1.json`.
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] If `pass_kind: functional` or `observation`: observation contract is present.
- [x] Sprint sweet spot honored: ≤2 files modified, one concept. (If not, split into a chain.)