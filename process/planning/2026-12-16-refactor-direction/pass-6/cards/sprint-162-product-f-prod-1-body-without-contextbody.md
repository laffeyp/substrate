---
id: 162
status: pending
phase: 6
pass_kind: docs
---

# Sprint 162 — product F-PROD-1 drops ContextBody

## scope

In `docs/specs/product_spec/draft8.md`, replace the **F-PROD-1** bullet so a Producer body is only `Body[In, Out]`, with `current_record_root()` for run-scoped paths — matching `src/substrate/producer/producer.py` (no `ContextBody` in `src/`).

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/api.md`, sections `Producer` and `current_record_root`
- `src/substrate/producer/producer.py`
- `src/substrate/topology/run_result.py`, `current_record_root`
- `docs/specs/product_spec/draft8.md`

## signal contract

### Emits

None — documentation. Signal contract: none — behavior-preserving.

### Consumes

- the files under `context_files`

### Invariants

- F-PROD-2 through F-PROD-4 are untouched.

## artifact contract

### Files created

- none

### Files modified

- `docs/specs/product_spec/draft8.md`

### Steps

Replace lines 351–358 (the full `- **F-PROD-1**` bullet) with:

```markdown
- **F-PROD-1** A Producer is declared from a typed async-generator
  body — `Body[In, Out]` (`(input: In, /) -> AsyncIterator[Out]`) —
  together with the event kinds it may emit (`emits`); its input is a
  typed Struct `In`, not `Any`. A body that needs the run's record
  root reads `current_record_root()` while the Producer runs. A
  stateless Producer is the body function itself; when each run needs a
  fresh body, the declaration's optional `state` callable supplies one.
  The runtime MUST consume until completion, failure, or cancellation,
  emitting the corresponding lifecycle events.
```

### Content assertions

- `sh -c "! grep -n ContextBody docs/specs/product_spec/draft8.md"` returns 0 (C11a: must fail on `28293b02` while line 353 still names `ContextBody`).
- `sh -c "grep -A6 'F-PROD-1' docs/specs/product_spec/draft8.md | grep -q current_record_root"` returns 0.

### Command exit codes

No Python files change: no ruff or pytest.

## observation contract

None — documentation only.

## done criteria

F-PROD-1 names only `Body` and documents `current_record_root()`; `ContextBody` does not appear in draft8.

## notes

- Technical spec §16 `ContextBody` is amended in deck docs-specs-technical.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract: none — behavior-preserving.
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; observation contract stated none.
- [x] Sprint sweet spot: one file, one concept.