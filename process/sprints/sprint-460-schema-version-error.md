# Sprint 460 — a typed error for an unsupported frame schema version (stage 10, wave A, card A4)

```yaml
---
id: 460
status: pending
phase: substrate-refactor-record (sequence stage 10 — reading the record)
pass_kind: architecture
depends_on: [459]
plan: stage-10 breakdown wave A; design r4:829 ("a typed error naming the kind and version")
---
```

## scope

Design r4:829: "A frame whose schema version the reader does not support raises a typed error naming the kind and version, as the product spec requires, and older session shapes keep reading through Struct defaults." Today `Record`'s typed decode (`read_model.py:69-72`, `msgspec.convert(payload, struct)`) has no version check: a frame NEWER than the reader supports raises a raw `msgspec.ValidationError` (the A2/A3 deviation), which does not name the kind or version. Make it a typed error.

- A frame's `schema` is `"{kind}@{version}"` (the writer forms `@1` for lifecycle, the producer-kind's `schema_version` for application — `bus.py:476`, `runtime.py:196`). In `Record`'s typed decode, parse the frame's version and compare it to the reader's supported version for that kind (the lifecycle Structs' current version — 1 today; derive it from the Struct/registry, do not hardcode a bare `1` if a per-kind version source exists).
- If the frame's version is GREATER than the reader supports: raise a typed `UnsupportedFrameVersion` (or the spec's name) naming the kind and the version — not a raw `ValidationError`. Home beside `Record` (`record/read_model.py` or a record-errors module); export through `substrate.api` if the product spec names it public.
- If the version is supported (equal) OR the frame is an OLDER shape (fewer fields): `msgspec.convert` as now — the Struct's defaults fill fields a later version added, so older session records keep reading.

Behaviour-preserving for every real record: all committed records are `@1` and the Structs are `@1`, so they decode exactly as before. The ONE change is that a frame newer than the reader (which no committed record is) raises a NAMED error instead of a raw `ValidationError`. A synthetic newer frame is the test.

## prerequisites

- 459 (the event-reading projections on `Record`; the typed decode is `Record`'s now).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-03-refactor-stage10-record/BREAKDOWN-2026-12-03-stage10-record.md`.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` — the typed-error sentence (`:829`).
- `src/substrate/record/read_model.py` — the typed decode (`:69-72`), `events()` (`:108`), the `Event.schema` use.
- `src/substrate/types.py` (`Event.schema`, `:81`) and `src/substrate/lifecycle.py` (the Structs; whether any declares a schema version).
- `src/substrate/kernel/bus.py` (`:476`) and `runtime.py` (`:196`, `:556`) — how `{kind}@{version}` is formed and where `schema_version` lives, so the reader's supported version comes from the same source.
- The product specification's requirement for this error (grep the specs under `process/` / `src` for the schema-version error wording), and the record/read_model tests.

## signal contract

### Emits
No new tag. Every committed record decodes byte-identically.

### Invariants
- `Record`'s typed decode raises a typed `UnsupportedFrameVersion` (naming kind and version) for a frame NEWER than the reader supports, not a raw `ValidationError`.
- A supported-version frame decodes as before; an older-shape frame decodes through Struct defaults; every committed record is unaffected.

## artifact contract

### Files modified
- `src/substrate/record/read_model.py` (and a record-errors home + `api.py` export if the error is public)
- the record/read_model test; `WORKING_AGREEMENT.md` if the error has a home row

### Content assertions
- `Record`'s typed decode compares the frame's schema version to the reader's and raises the typed error on a newer one; the error message names the kind and the version.
- The reader's supported version comes from the Struct/version source, not a bare literal (unless that is the only source).

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py tests/test_record_read_model_457.py <the record tests> -q` 0, golden master byte-identical.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test builds a synthetic frame with a kind at a version higher than the reader supports (e.g. `substrate.RunStarted@2`) and asserts `record.events()` raises the typed error naming `RunStarted` and `2` — not a bare `ValidationError`. A frame at the supported version decodes to its Struct. A frame missing a field the Struct defaults decodes through the default (an older shape still reads).
- Every committed `ci_mode` record decodes with no error; the golden master is byte-identical.

## done criteria

A frame whose schema version the reader does not support raises a typed error naming the kind and version; supported and older-shape frames decode as before; every committed record is byte-identical; the golden master holds; the suite green. Wave A's read model is then feature-complete; B1 moves `topology_graph` with the manifest Struct and removes the last `record: Any`.

## notes

Behaviour-preserving: no committed record changes — all are `@1`, decoded by the `@1` Structs. The typed error fires only for a frame NEWER than the reader, which no real record is; the test synthesizes one. Older shapes (fewer fields) must still decode through Struct defaults — do NOT raise on a missing optional field, only on an unsupported (too-new) version. Derive the reader's supported version from the same place the writer's `schema_version` lives, so they cannot drift.

## self-review checklist

- [ ] `Record`'s typed decode raises a typed `UnsupportedFrameVersion` (kind + version) on a too-new frame, not a raw `ValidationError`.
- [ ] Supported-version frames decode to Structs; older-shape (fewer-field) frames decode through defaults; no raise on a missing optional field.
- [ ] Reader's supported version comes from the Struct/version source (not drift-prone); every committed record decodes clean; golden master byte-identical.
- [ ] Error home + api export (if public) recorded; full suite + mypy + lint green.
```
