---
id: 164
status: pending
phase: 6
pass_kind: docs
---

# Sprint 164 — product F-API-1 drops Fragment and run(topology)

## scope

In `docs/specs/product_spec/draft8.md`, replace **F-API-1** (lines 606–612) so the public API lists `Topology.run` as the way to run a topology, `Runtime` only for code that constructs a Runtime to reach a live run (`await runtime.run(topology)` on that instance; `Topology.run` is the way to start from a declaration), drops `Fragment`, and names composition and outside-input surfaces — matching `docs/api.md` and `pass-6/T0.md`.

## prerequisites

- 163 (same file; quote F-API-1 by id, not by inventory line number)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-6/T0.md`, "`Runtime.run`"
- `docs/api.md`, sections `Topology`, `Runtime`, `input_producer`, `topology_producer`, `append_input`
- `src/substrate/__init__.py`, public exports
- `docs/specs/product_spec/draft8.md`

## signal contract

### Emits

None — documentation. Signal contract: none — behavior-preserving.

### Consumes

- the files under `context_files`

### Invariants

- F-API-2 and following API bullets are untouched in this card.

## artifact contract

### Files created

- none

### Files modified

- `docs/specs/product_spec/draft8.md`

### Steps

Replace lines 606–612 (the full `- **F-API-1**` bullet) with:

```markdown
- **F-API-1** The nine pieces, `Topology` (with `includes` for
  composition), `Initial`, `Runtime` (machinery under `Topology.run`;
  code that holds a live run constructs one and awaits
  `runtime.run(topology)` on that instance; `Topology.run` is the way
  to start from a declaration), `input_producer`,
  `topology_producer`, `append_input`, standard Views, standard
  policies, the typed `Record` read surface, replay and inspection
  helpers, and the conformance helpers are the public API, exported
  from the package root and documented in `docs/api.md`; everything
  else is private. Public API is fully typed (`py.typed`).
```

### Content assertions

- `sh -c "grep -A8 '^- \*\*F-API-1\*\*' docs/specs/product_spec/draft8.md | grep -q 'runtime.run(topology)'"` returns 0.
- `sh -c "grep -A8 '^- \*\*F-API-1\*\*' docs/specs/product_spec/draft8.md | grep -q input_producer"` returns 0.
- `sh -c "grep -A8 '^- \*\*F-API-1\*\*' docs/specs/product_spec/draft8.md | grep -qv Fragment"` returns 0.
- `sh -c "test \$(grep -c '^- \*\*F-API-1\*\*' docs/specs/product_spec/draft8.md) -eq 1"` returns 0.

### Command exit codes

- `sh -c "test \$(grep -c '^- \*\*F-API-1\*\*' docs/specs/product_spec/draft8.md) -eq 1"` returns 0.

No Python files change: no ruff or pytest.

## observation contract

None — documentation only.

## done criteria

F-API-1 matches `docs/api.md` on Topology.run vs Runtime.run and names no `Fragment`.

## notes

- `docs/api.md` is amended in deck docs-api-forms (cards 191–220).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract: none — behavior-preserving.
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; observation contract stated none.
- [x] Sprint sweet spot: one file, one concept.