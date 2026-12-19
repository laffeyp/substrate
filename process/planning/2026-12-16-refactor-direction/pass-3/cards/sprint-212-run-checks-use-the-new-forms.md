---
id: 212
status: pending
phase: 3
pass_kind: functional
---

# Sprint 212 — conformance checks 1 to 9 use the new forms

## scope

`conformance/run_checks.py` runs each topology with `Topology.run`. Check 2 composes its topology from two others and gives its Trigger a `Predicate`; check 6 makes its second run with `Topology.resume` and an `input_producer`; check 7 runs the inner topology in a `topology_producer`; check 8 gives its Trigger a `Predicate`.

## prerequisites

- 067, 073 (the Predicate and the Trigger that takes its name)
- 126 (puts `RunStatus` in `bus/phase.py`)
- 134, 148 (resume a run with a Producer, and give the Topology `run` and `resume`)
- 149, 150 (the two Producers)
- 153, 154 (let a Topology be composed of others)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the table of public forms and the gate
- `src/substrate/conformance/run_checks.py`
- `src/substrate/topology/topology.py`
- `src/substrate/topology/runtime.py`, `_resume_bootstrap`
- `src/substrate/producer/input_producer.py`
- `src/substrate/producer/topology_producer.py`
- `tests/conformance/test_conformance.py`

## signal contract

### Emits

- every lifecycle kind a run emits; no kind and no field is added

### Consumes

- the files under `context_files`

### Invariants

- Each check keeps its number, its name and what it passes and fails on, but for the count in check 6 that the notes give.
- `BASIC`, `COUNTER` and `CountReached` keep their names, which `record_checks.py` and `tests/producer/test_composition.py` import.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/conformance/run_checks.py`

### Edits

**`src/substrate/conformance/run_checks.py`**, lines 23–36. Old:

```python
from ..event.lifecycle import InvalidReason, ProducerFailed
from ..producer.definition import Producer
from ..topology.definition import Initial, Topology
from ..trigger import Trigger
from ..producer.embedded import Embedded, EmbeddedInput
from ..termination.policy import Decision, TerminationPolicy, quiescence
from ..termination.recipes import threshold_count
from ..runtime.external_event import append_at_rest
from ..runtime.execution import Runtime
from ..trigger import Once, PerEvent
from ..runtime.run_result import RunStatus
from ..record.projections.divergence import first_divergence
from ..record.replay import replay
from ..record.record_reader import read_record
```

New:

```python
from ..bus.phase import RunStatus
from ..event.lifecycle import InvalidReason, ProducerFailed
from ..predicate.predicate import Predicate
from ..producer.input_producer import input_producer
from ..producer.producer import Producer
from ..producer.topology_producer import Export, topology_producer
from ..record.projections.divergence import first_divergence
from ..record.record_reader import read_record
from ..record.replay import replay
from ..termination.policy import Decision, TerminationPolicy, quiescence
from ..termination.recipes import threshold_count
from ..topology.topology import Initial, Topology
from ..trigger import Ctx, Once, PerEvent, Trigger
```

**`src/substrate/conformance/run_checks.py`**, lines 84–86, in `check_1_retry_enrichment`. Old:

```python
    await Runtime(root).run(topo)
    envs = list(read_record(root))
    failed = [e for e in envs if e["kind"] == PRODUCER_FAILED]
```

New:

```python
    await topo.run(root)
    envs = list(read_record(root))
    failed = [e for e in envs if e["kind"] == PRODUCER_FAILED]
```

**`src/substrate/conformance/run_checks.py`**, lines 111–131, the beginning of `check_2_single_cascade`. Old:

```python
async def check_2_single_cascade(root: Path) -> CheckResult:
    async def doubler(inp: Any) -> AsyncIterator[CountReached]:
        yield CountReached(n=inp["n"] * 2)

    doubler_p: Producer[Any, CountReached] = Producer(doubler, (CountReached,))
    double: Trigger[CountReached, Any] = Trigger(
        on=CountReached,
        start=doubler_p,
        when=lambda c: c.event.n == 1,
        input=lambda c: {"n": c.event.n},
        policy=Once(),
    )
    topo = Topology(
        producers=(COUNTER, doubler_p),
        triggers=(double,),
        initial=(Initial(COUNTER, None),),
        termination=quiescence(),
    )
    await Runtime(root).run(topo)
    envs = list(read_record(root))
    seqs = [e["seq"] for e in envs]
```

New:

```python
async def check_2_single_cascade(root: Path) -> CheckResult:
    async def doubler(inp: Any) -> AsyncIterator[CountReached]:
        yield CountReached(n=inp["n"] * 2)

    def is_first(context: Ctx[CountReached]) -> bool:
        return context.event.n == 1

    doubler_p: Producer[Any, CountReached] = Producer(doubler, (CountReached,))
    double: Trigger[CountReached, Any] = Trigger(
        on=CountReached,
        start=doubler_p,
        when=Predicate(is_first),
        input=lambda c: {"n": c.event.n},
        policy=Once(),
    )
    doubling = Topology(producers=(doubler_p,), triggers=(double,))
    topo = Topology(initial=BASIC.initial, termination=quiescence(), includes=(BASIC, doubling))
    await topo.run(root)
    envs = list(read_record(root))
    seqs = [e["seq"] for e in envs]
```

**`src/substrate/conformance/run_checks.py`**, line 147, in `check_3_backpressure`. Old:

```python
    await Runtime(root, admission=1).run(BASIC)
```

New:

```python
    await BASIC.run(root, admission=1)
```

**`src/substrate/conformance/run_checks.py`**, lines 167–169, in `check_4_invalid_emission`. Old:

```python
    await Runtime(root).run(topo)
    envs = list(read_record(root))
    inv = [e for e in envs if e["kind"] == PRODUCER_EMITTED_INVALID]
```

New:

```python
    await topo.run(root)
    envs = list(read_record(root))
    inv = [e for e in envs if e["kind"] == PRODUCER_EMITTED_INVALID]
```

**`src/substrate/conformance/run_checks.py`**, line 182, in `check_5_quiescence`. Old:

```python
    result = await Runtime(root).run(BASIC)
```

New:

```python
    result = await BASIC.run(root)
```

**`src/substrate/conformance/run_checks.py`**, lines 191–193, the beginning of `check_6_replay_roundtrip`. Old:

```python
async def check_6_replay_roundtrip(root: Path) -> CheckResult:
    await Runtime(root).run(BASIC)
    r2 = replay(root, level="2")
```

New:

```python
async def check_6_replay_roundtrip(root: Path) -> CheckResult:
    outside_counts = input_producer(CountReached)
    topo = Topology(
        producers=(outside_counts,),
        initial=BASIC.initial,
        termination=BASIC.termination,
        includes=(BASIC,),
    )
    await topo.run(root, persistent=True)
    r2 = replay(root, level="2")
```

**`src/substrate/conformance/run_checks.py`**, lines 202–204, in `check_6_replay_roundtrip`. Old:

```python
    append_at_rest(root, CountReached(n=0))
    r2_runs = replay(root, level="2")
    if r2_runs.mismatches or r2_runs.decisions_verified != r2.decisions_verified:
```

New:

```python
    await topo.resume(root, Initial(outside_counts, CountReached(n=0)))
    r2_runs = replay(root, level="2")
    if r2_runs.mismatches or r2_runs.decisions_verified != r2.decisions_verified + 1:
```

**`src/substrate/conformance/run_checks.py`**, lines 233–242, in `check_7_export_boundary`. Old:

```python
    inner_root = root.parent / "c7-inner"
    embedded_p: Embedded[Any, Any] = Embedded.of(
        BASIC, (OuterTick,), exports={CountReached: OuterTick}
    )
    outer = Topology(
        producers=(embedded_p,),
        initial=(Initial(embedded_p, EmbeddedInput(inner_root=str(inner_root))),),
        termination=quiescence(),
    )
    await Runtime(root).run(outer)
```

New:

```python
    inner_root = root.parent / "c7-inner"
    inner_run = topology_producer(
        BASIC,
        (Export(CountReached, OuterTick, lambda count: OuterTick(n=count.n)),),
        record_root=Path,
    )
    outer = Topology(
        producers=(inner_run,),
        initial=(Initial(inner_run, str(inner_root)),),
        termination=quiescence(),
    )
    await outer.run(root)
```

**`src/substrate/conformance/run_checks.py`**, line 261, in `check_8_quarantine`. Old:

```python
        when=slow_pred,
```

New:

```python
        when=Predicate(slow_pred),
```

**`src/substrate/conformance/run_checks.py`**, lines 276–278, in `check_8_quarantine`. Old:

```python
    await Runtime(root).run(topo)
    envs = list(read_record(root))
    q = [e for e in envs if e["kind"] == PREDICATE_QUARANTINED]
```

New:

```python
    await topo.run(root)
    envs = list(read_record(root))
    q = [e for e in envs if e["kind"] == PREDICATE_QUARANTINED]
```

**`src/substrate/conformance/run_checks.py`**, lines 297–302, in `check_9_determinism`. Old:

```python
async def check_9_determinism(root: Path) -> CheckResult:
    await Runtime(root).run(BASIC)
    r_a = replay(root, level="1")
    r_b = replay(root, level="1")
    second = root.parent / "c9-b"
    await Runtime(second).run(BASIC)
```

New:

```python
async def check_9_determinism(root: Path) -> CheckResult:
    await BASIC.run(root)
    r_a = replay(root, level="1")
    r_b = replay(root, level="1")
    second = root.parent / "c9-b"
    await BASIC.run(second)
```

### Content assertions

- `sh -c '! grep -nE "Runtime\(|Embedded|append_at_rest|\.definition|run_result|execution" src/substrate/conformance/run_checks.py'`
- `sh -c 'for form in "includes=" "Predicate(" "input_producer(" "topology_producer(" ".resume("; do grep -qF "$form" src/substrate/conformance/run_checks.py || exit 1; done'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/conformance/run_checks.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/conformance/run_checks.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/conformance tests/producer/test_composition.py tests/test_structure.py` returns 0
- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf` returns 0

## observation contract

### Expected log substrings

- `substrate conformance --no-perf` reports checks 1 to 5 and 7 to 9 as passed, and check 6 as `DEFERRED (spec-amended A1.1)` with `Level 2 PASSED`.

### Expected runtime signals

- In the record of check 6: two `substrate.RunStarted`, the second with `previous_run_id`, and in the second run one `substrate.TriggerFired` with `factory` `input-count-reached`.

## rules

- 11: a check names the forms a user of the library has.
- 12: the checks use the library's `Topology.run`, `resume`, `input_producer` and `topology_producer` and write no helper.
- 17: the Predicate of check 2 has a name, and it goes into the Trigger's id.

## done criteria

Each new public form of the run is used by a conformance check that passes.

## notes

The plan's gate: "Every new public form exists and is covered by tests and conformance". The Bus a Topology holds is under every check, since `Topology.run` opens it.

**Check 6 counts one decision more.** `append_at_rest` wrote the outside event without a Producer, so the second run had no decision to verify. The event now comes from a Producer, whose start is one `TriggerFired`, and Level 2 verifies its input like any other. The old form stays covered by `tests/runtime/test_append_at_rest.py`.

**Check 1 keeps `external=(ProducerFailed,)`.** The constructor asks that some part emit what a Trigger listens to, and `external` is the one way to name an event the run itself emits. `DECK-callers.md` reports that no new form does this.

The record of the inner run in check 7 is where the Producer's input, a path, says; `record_root=Path` reads it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
