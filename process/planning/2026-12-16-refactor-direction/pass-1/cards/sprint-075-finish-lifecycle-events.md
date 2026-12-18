# Sprint 075 — finish `runtime/lifecycle_events.py`

---
id: 075
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/runtime/lifecycle_events.py` opens with one sentence. The checkable property: the docstring is that sentence, and the module passes the form checks.

## prerequisites

- 014, 020

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings"
- `src/substrate/runtime/lifecycle_events.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no line below the docstring changes

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/lifecycle_events.py`

### Edits

Lines 3–40, old:

```python
"""One frozen msgspec Struct per lifecycle kind — the typed form of the twelve
reserved kernel events (kernel v15 lifecycle table; design paper "Lifecycle events").

Stage 3 of the substrate typed-pieces refactor (SEQUENCE-2026-11-09). Today
each of the twelve `kinds.LIFECYCLE_KINDS` is a bare string whose payload is a dict
literal built at the emit site (`bus.py`, `runtime/execution.py`), and every
reader re-parses it with `isinstance(payload, dict)` probes. This module adds a typed
constructor and decode target for each kind BESIDE that dict path. It moves nothing: the
emit sites and the readers still run the dict path; stage 4 points the emitters here and
stage 10 points the readers here.

The contract this stage proves is byte-identity. Each Struct, encoded through
`encoding.canonical_bytes` (the RFC-8785 pipeline), produces the exact bytes the current
dict literal produces for the same values. `tests/kernel/test_lifecycle_structs.py` asserts
all twelve.

`omit_defaults=True` and `msgspec.UNSET` carry the optional fields. A field absent from
today's dict (TriggerFired's `input_blob` on the inline path, ProducerFailed's
`inner_run_id` off the composition path) defaults to `UNSET`, which msgspec omits from
the wire — a `None` default would instead be dropped by `omit_defaults` exactly when the
value IS `None`, which silently loses a legitimately-null field such as
`TriggerFired.resolved_input: null` (the design paper's note). Required fields carry no
default, so `omit_defaults` never touches them.

Field types are deliberately conservative at this stage: scalar ids, hashes, errors,
slots and enum reasons are typed; genuinely-arbitrary canonical JSON the kernel places on
the wire (a resolved input, a raw offending payload, the RunStarted manifest, a
finalisation payload) is typed `Any`. Stage 4/10 can tighten `Any` to a `CanonicalValue`
alias and `str` to `InstanceId`/`ProducerKind`/`ContentHash` once 's id types land
in `types.py`; narrowing a field's declared type does not change the encoded bytes
(`msgspec.to_builtins` reads the runtime value), so that tightening is byte-safe.

`producer` fields carry `ProducerRef` (its canonical home is `types.py`); the subject
ProducerRef the lifecycle payload carries (P-SUBJECT-ID) rides as a nested Struct, which
encodes `{kind, instance, parent}` with `parent` always present (ProducerRef is not
`omit_defaults`), matching today's hand-built `{"kind":..,"instance":..,"parent":..}`
dict.
"""
```

New:

```python
"""The twelve lifecycle events as frozen Structs, and the manifest a RunStarted carries."""
```

### Content assertions

- `grep -qxF '"""The twelve lifecycle events as frozen Structs, and the manifest a RunStarted carries."""' src/substrate/runtime/lifecycle_events.py` returns 0
- `sh -c '! grep -q "_support" src/substrate/runtime/lifecycle_events.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/lifecycle_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/lifecycle_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/runtime/lifecycle_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/lifecycle_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "runtime/lifecycle_events.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_lifecycle_structs.py tests/kernel/test_vocabulary_parity.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The module meets the form, and the checks return 0.

## notes

Card 014 already changed this module's imports and added `RunFailureReason`, and card 020 added `INITIAL_TRIGGER_ID`; all three stand below the docstring, so its line numbers hold. The `# NOTE:` comment under the docstring stays: the plan gives it to pass 2 (comment 12). substrate-ui imports `ProducerCancelled` from this module; the path and the name stay.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
