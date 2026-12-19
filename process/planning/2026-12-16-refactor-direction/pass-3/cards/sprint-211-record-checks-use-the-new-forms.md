---
id: 211
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 211 — conformance checks 10 to 17 use the new forms

## scope

`conformance/record_checks.py` runs each topology with `Topology.run`, asks `view_at` about a `kind_count` View, and catches `ProducerNotFoundError`. It names no old module path, projection class or error name.

## prerequisites

- 001 (adds `ProducerNotFoundError`)
- 071, 072 (`kind_count`, and `view_at` with a View)
- 148 (gives the Topology its `run`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, the gate of pass 3
- `src/substrate/conformance/record_checks.py`
- `src/substrate/conformance/run_checks.py`, `BASIC`, `COUNTER` and `CountReached`
- `src/substrate/record/projections/provenance.py`, `view_at`
- `src/substrate/topology/topology.py`
- `src/substrate/topology/runtime.py`, `RunOptions`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each check keeps its number, its name and what it passes and fails on.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/conformance/record_checks.py`

### Edits

**`src/substrate/conformance/record_checks.py`**, lines 12–26. Old:

```python
from ..event.kinds import INPUT_BUILD_FAILED, PRODUCER_COMPLETED, PRODUCER_STARTED
from ..producer.definition import Producer
from ..topology.definition import Initial, Topology
from ..trigger import Trigger
from ..exceptions import BusLockedError, ProducerNotFound
from ..termination.policy import quiescence
from ..termination.recipes import threshold_count
from ..runtime.execution import Runtime
from ..trigger import PerEvent
from ..view.standard import KindCount
from ..record import locking
from ..record.projections.provenance import trace_ancestry, view_at
from ..record.projections.divergence import first_divergence
from ..record.replay import replay
from ..record.record_reader import read_record
```

New:

```python
from ..event.kinds import INPUT_BUILD_FAILED, PRODUCER_COMPLETED, PRODUCER_STARTED
from ..exceptions import BusLockedError, ProducerNotFoundError
from ..producer.producer import Producer
from ..record import locking
from ..record.projections.divergence import first_divergence
from ..record.projections.provenance import trace_ancestry, view_at
from ..record.record_reader import read_record
from ..record.replay import replay
from ..termination.policy import quiescence
from ..termination.recipes import threshold_count
from ..topology.topology import Initial, Topology
from ..trigger import PerEvent, Trigger
from ..view.standard import kind_count
```

**`src/substrate/conformance/record_checks.py`**, lines 32–50, `check_10_locking`. Old:

```python
async def check_10_locking(root: Path) -> CheckResult:
    persist = root.parent / "c10-persist"
    fd = locking.acquire_lock(persist, start_time=time.time())
    try:
        Runtime(persist, persistent=True)
        try:
            await Runtime(persist, persistent=True).run(BASIC)
            return CheckResult(
                10, "Persistent-bus locking", Status.FAIL, "second runtime did not fail fast"
            )
        except BusLockedError:
            return CheckResult(
                10,
                "Persistent-bus locking",
                Status.PASS,
                "second runtime failed fast (BusLockedError)",
            )
    finally:
        locking.release_lock(fd)
```

New:

```python
async def check_10_locking(root: Path) -> CheckResult:
    persist = root.parent / "c10-persist"
    fd = locking.acquire_lock(persist, start_time=time.time())
    try:
        await BASIC.run(persist, persistent=True)
    except BusLockedError:
        return CheckResult(
            10,
            "Persistent-bus locking",
            Status.PASS,
            "second runtime failed fast (BusLockedError)",
        )
    finally:
        locking.release_lock(fd)
    return CheckResult(
        10, "Persistent-bus locking", Status.FAIL, "second runtime did not fail fast"
    )
```

**`src/substrate/conformance/record_checks.py`**, lines 70–72, in `check_11_provenance`. Old:

```python
    await Runtime(root).run(topo)
    envs = list(read_record(root))
    started = [e for e in envs if e["kind"] == PRODUCER_STARTED]
```

New:

```python
    await topo.run(root)
    envs = list(read_record(root))
    started = [e for e in envs if e["kind"] == PRODUCER_STARTED]
```

**`src/substrate/conformance/record_checks.py`**, line 81. Old:

```python
    except ProducerNotFound as exc:
```

New:

```python
    except ProducerNotFoundError as exc:
```

**`src/substrate/conformance/record_checks.py`**, lines 88–93, in `check_12_view_at`. Old:

```python
async def check_12_view_at(root: Path) -> CheckResult:
    await Runtime(root).run(BASIC)
    envs = list(read_record(root))
    cr_seqs = [e["seq"] for e in envs if e["kind"] == "CountReached"]
    at_2 = view_at(root, cr_seqs[1], KindCount("CountReached"))
    at_last = view_at(root, max(e["seq"] for e in envs), KindCount("CountReached"))
```

New:

```python
async def check_12_view_at(root: Path) -> CheckResult:
    await BASIC.run(root)
    envs = list(read_record(root))
    cr_seqs = [e["seq"] for e in envs if e["kind"] == "CountReached"]
    counts = kind_count(CountReached)
    at_2 = view_at(root, cr_seqs[1], counts)
    at_last = view_at(root, max(e["seq"] for e in envs), counts)
```

**`src/substrate/conformance/record_checks.py`**, lines 117–118, in `check_13_divergence`. Old:

```python
    await Runtime(root).run(built([1, 2, 3]))
    await Runtime(b_root).run(built([1, 2, 99]))
```

New:

```python
    await built([1, 2, 3]).run(root)
    await built([1, 2, 99]).run(b_root)
```

**`src/substrate/conformance/record_checks.py`**, lines 134–135, in `check_14_diagnostic_invariance`. Old:

```python
    await Runtime(root).run(BASIC)
    await Runtime(on_root, diagnostics=True).run(BASIC)
```

New:

```python
    await BASIC.run(root)
    await BASIC.run(on_root, diagnostics=True)
```

**`src/substrate/conformance/record_checks.py`**, lines 162–163, in `check_16_torn_tail`. Old:

```python
    await Runtime(root).run(BASIC)
    hot = next(p for p in root.glob("events-*.jsonl"))
```

New:

```python
    await BASIC.run(root)
    hot = next(p for p in root.glob("events-*.jsonl"))
```

**`src/substrate/conformance/record_checks.py`**, lines 209–211, in `check_17_input_build_failed`. Old:

```python
    await Runtime(root).run(topo)
    envs = list(read_record(root))
    ibf = [
```

New:

```python
    await topo.run(root)
    envs = list(read_record(root))
    ibf = [
```

### Content assertions

- `sh -c '! grep -nE "Runtime\(|KindCount|ProducerNotFound\b|\.definition|execution" src/substrate/conformance/record_checks.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/conformance/record_checks.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/conformance/record_checks.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/conformance tests/test_structure.py` returns 0
- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf` returns 0

## observation contract

### Expected log substrings

- `substrate conformance --no-perf` reports checks 10, 11, 12, 13, 14, 16 and 17 as passed.

## rules

- 12: `Topology.run` takes the options of a run, so no check makes a `Runtime`.
- 14: in check 10 the failure it waits for is caught around one line.
- 19: the one error that says the lock held is caught; any other passes.

## done criteria

Checks 10 to 17 pass on the new forms.

## notes

The plan's gate asks that every new form be covered by conformance. Check 12 covers the View, folded from a record twice from one declaration; checks 10 and 14 cover the options of `Topology.run`.

Check 10 made a `Runtime` and threw it away before it made the one it ran; nothing reads the first.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
