# Sprint 454 — the embedded producer's inner_root becomes a typed input Struct (stage 9, composition, card 6)

```yaml
---
id: 454
status: pending
phase: substrate-refactor-composition (sequence stage 9 — composition)
pass_kind: architecture
depends_on: [453]
plan: design r4:663-665 ("Replace Primitive with Object for the `inner_root` key")
---
```

## scope

The follow-on the export-map card (452) left: the embedded producer reads its inner record root from an UNTYPED input dict. `_inner_root_from_input` (`composition.py:281`) does `input.get("inner_root")` and raises `InnerRootRequired` if absent; the two embedding topologies thread it as a dict — `reference/r3_codesynth.py:224` (`Initial(codesynth, {"inner_root": inner_root})`) and `conformance/conformance.py:339` (`Initial(embedded_p, {"inner_root": str(inner_root)})`). The design (r4:665): "Replace Primitive with Object for the `inner_root` key" — the required `inner_root` becomes a field of a typed input Struct.

- Add an `EmbeddedInput(Struct, frozen=True)` with `inner_root: str` in `composition.py` (beside the embedded machinery). The two `Initial(...)` callers build `EmbeddedInput(inner_root=...)` instead of a bare dict.
- `_inner_root_from_input` reads the typed field (`input.inner_root`) and keeps the required-or-raise contract (`InnerRootRequired` when absent/empty). If a live path can still pass a mapping, keep a tolerant read; otherwise type it to `EmbeddedInput`.

Behaviour-preserving: the embedded producer's resolved input is recorded in the outer `TriggerFired.resolved_input` (the §20 provenance link). A `msgspec` Struct `EmbeddedInput(inner_root="x")` encodes to the SAME `{"inner_root": "x"}` object the dict produced, so the recorded `resolved_input` bytes are identical; the run still refuses a missing `inner_root` the same way.

## prerequisites

- 452 (the export map on the `Embedded` declaration; the embedded machinery in focus).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` — the inner_root sentence (`:663-665`).
- `src/substrate/kernel/composition.py` — `_inner_root_from_input` (`:281`), the `start` callable that calls it (`:199`), `InnerRootRequired` (`:273`), the contract docstring (`:181-185`).
- `src/substrate/reference/r3_codesynth.py` (`:224`) and `src/substrate/conformance/conformance.py` (`:329-339`) — the two callers.
- The composition/embedded tests and `conformance --no-perf` check 7; any test pinning the embedded `TriggerFired.resolved_input`.

## signal contract

### Emits
No new tag. The recorded `resolved_input` for an embedded run is byte-identical.

### Invariants
- `EmbeddedInput(inner_root: str)` exists; the two embedding topologies build it; `_inner_root_from_input` reads the typed field and still raises `InnerRootRequired` when absent.
- The embedded producer's recorded `TriggerFired.resolved_input` is the same `{"inner_root": ...}` object as before.

## artifact contract

### Files modified
- `src/substrate/kernel/composition.py`, `src/substrate/reference/r3_codesynth.py`, `src/substrate/conformance/conformance.py`
- the composition/embedded tests; `WORKING_AGREEMENT.md` (the `EmbeddedInput` home)

### Content assertions
- `composition.py` defines `class EmbeddedInput`; the two callers pass `EmbeddedInput(inner_root=...)`, not a bare dict.
- `_inner_root_from_input` reads `input.inner_root` (typed), not an untyped `get("inner_root")` as the only path.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py <the composition/embedded tests> -q` 0, golden master byte-identical.
- `.venv/bin/substrate conformance --no-perf` passes (the embedded check 7).
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test runs an embedded topology with `EmbeddedInput(inner_root=...)` and asserts the recorded `TriggerFired.resolved_input` is the same `{"inner_root": ...}` object as the dict gave, the inner run exports the same kind, and a missing `inner_root` still raises `InnerRootRequired`.
- The embedded conformance check and the golden master stay green.

## done criteria

The embedded producer's `inner_root` is a field of a typed `EmbeddedInput` Struct; the two embedding topologies build it; `_inner_root_from_input` reads it typed and keeps the required-or-raise contract; the recorded `resolved_input` is byte-identical; the embedded conformance check and the suite are green. Stage 9's remaining Work is then only `on_failure`.

## notes

Behaviour-preserving: the recorded `resolved_input` must stay `{"inner_root": "..."}` — a `msgspec` Struct encodes to that same object, so do not add fields that would change the recorded bytes. Keep the missing-`inner_root` refusal exactly (`InnerRootRequired`). If replay or a parked record can still feed a mapping, keep `_inner_root_from_input` tolerant of both; otherwise type it. Grep both repos for any other builder of the embedded input before changing the shape.

## self-review checklist

- [ ] `EmbeddedInput(inner_root: str)` defined; the two callers build it; `_inner_root_from_input` reads the typed field and still raises `InnerRootRequired` when absent.
- [ ] Recorded `TriggerFired.resolved_input` byte-identical (`{"inner_root": ...}`); the inner run exports the same kind.
- [ ] Embedded conformance check + golden master byte-identical; a test pins the resolved_input and the missing-root refusal.
- [ ] `WORKING_AGREEMENT.md` records `EmbeddedInput`'s home; full suite + mypy + lint green; both repos grepped for embedded-input builders.
```
