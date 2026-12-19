---
id: 262
status: pending
phase: 3
pass_kind: functional
---

# Sprint 262 — conformance check 1 and the cancel tests listen to lifecycle events without `external`

## scope

`check_1_retry_enrichment` in `conformance/run_checks.py` and `_park_on_cancel_topo` in `tests/runtime/test_cancel_producer.py` declare a Topology whose Trigger is on a lifecycle event, and neither passes `external`. Each runs its Topology, so each shows that such a Trigger fires.

## prerequisites

- 212 (changes `conformance/run_checks.py`)
- 217 (changes `tests/runtime/test_cancel_producer.py`)
- 261 (accepts a Trigger on a lifecycle event)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-3/DECK-callers.md`, "Gaps", 1
- `src/substrate/topology/topology.py`, `_refuse_unconnected`
- `src/substrate/conformance/run_checks.py`
- `tests/runtime/test_cancel_producer.py`

## signal contract

### Emits

- every lifecycle kind a run emits; no kind and no field is added

### Consumes

- the files under `context_files`

### Invariants

- Check 1 keeps its number, its name and what it passes and fails on.
- No test changes but for the argument that goes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/conformance/run_checks.py`
- `tests/runtime/test_cancel_producer.py`

### Edits

**`src/substrate/conformance/run_checks.py`**, lines 81–83 at `09bec2f0`, in `check_1_retry_enrichment`. Old:

```python
        termination=quiescence(),
        external=(ProducerFailed,),
    )
```

New:

```python
        termination=quiescence(),
    )
```

**`tests/runtime/test_cancel_producer.py`**, lines 76–79 at `09bec2f0`, in `_park_on_cancel_topo`. Old:

```python
            quiescence(),
        ),
        external=(ProducerCancelled,),
    )
```

New:

```python
            quiescence(),
        ),
    )
```

### Content assertions

- `sh -c '! grep -n "external=(" src/substrate/conformance/run_checks.py tests/runtime/test_cancel_producer.py'`
- `grep -q "on=ProducerFailed" src/substrate/conformance/run_checks.py`
- `grep -q "on=ProducerCancelled" tests/runtime/test_cancel_producer.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/conformance/run_checks.py tests/runtime/test_cancel_producer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/conformance/run_checks.py tests/runtime/test_cancel_producer.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/conformance tests/runtime/test_cancel_producer.py` returns 0
- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf` returns 0

## observation contract

### Expected log substrings

- `substrate conformance --no-perf` reports check 1, `Retry enrichment`, as passed.

### Expected runtime signals

- In the record of check 1: one `substrate.ProducerFailed`, then one `substrate.TriggerFired` whose `trigger_id` is that of the Trigger on it.
- In the record of `test_cancel_producer_with_park_subscriber_pauses_run`: `substrate.ProducerCancelled`, then `Park`.

## rules

- 11: the two Topologies no longer repeat what the library knows, that a run emits its lifecycle events.

## done criteria

No Topology under `conformance/` uses `external`, and check 1 still passes.

## notes

The note of card 212 says that check 1 keeps `external` because no new form takes its place. Card 261 gives that form: nothing has to be declared.

`external=` before a bracket is what the assertion looks for; the words `cause="external"` in the cancel tests are the cause of a cancellation and stay.

Two other places name a lifecycle event in `external`, and `external` works until pass 6: the example `examples/spec_references/pipeline.py` (pass 4) and the session topology of substrate-ui with its tests (pass 5).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
