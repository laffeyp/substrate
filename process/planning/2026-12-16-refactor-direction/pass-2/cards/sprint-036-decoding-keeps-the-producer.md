---
id: 036
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 036 — the decoding test compares the Producer too

## scope

`test_events_are_typed_in_seq_order_and_match_the_dicts` in `tests/record/test_record_read_model.py` compares each Event's `producer` with the frame it was decoded from. With that it covers all six fields of an Event.

## prerequisites

- 005 (changes the test file)
- 016 (decodes with msgspec)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1
- `tests/record/test_record_read_model.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No other assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_record_read_model.py`

### Edits

**`tests/record/test_record_read_model.py`**, line 45. Old:

```python
        assert (event.kind, event.schema, event.t) == (env["kind"], env["schema"], env["t"])
```

New:

```python
        assert (event.kind, event.schema, event.t) == (env["kind"], env["schema"], env["t"])
        assert msgspec.to_builtins(event.producer) == env["producer"]
```

### Content assertions

- `grep -q "assert msgspec.to_builtins(event.producer) == env\[\"producer\"\]" tests/record/test_record_read_model.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_record_read_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_record_read_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_record_read_model.py` returns 0

## observation contract

None; the card strengthens a test.

## rules

- 21: the test reads a record through `Record.events`, as a caller does, and compares what it gives with the frames.

## done criteria

The test passes and compares the Producer.

## notes

The record it reads, `fan_out_and_cancel`, holds application events with a Producer and lifecycle events with none; `msgspec.to_builtins(None)` is `None`. Until now `Event.from_envelope(env) == event`, in `test_runtime_liveness.py`, was the one assertion that a decoded Event keeps its Producer. Card 037 removes it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
