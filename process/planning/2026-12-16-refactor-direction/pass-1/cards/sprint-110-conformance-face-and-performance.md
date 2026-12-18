# Sprint 110 — The `conformance` package states its names

---
id: 110
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/conformance/__init__.py` and `src/substrate/conformance/performance.py`. The package face imports its public names and lists them in `__all__`; `performance.py` opens with one plain sentence, loses its `NOTE` comment, and imports every name from its home in the form. Verifiable property: both modules pass the structure test and the form lint.

## prerequisites

- 012 (creates `src/substrate/event/kinds.py`)
- 026 (defines `ViewShape` in `src/substrate/view/definition.py`)
- 028 (defines `ViewName` there)
- 109

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` ("Package faces", "Imports of `_support` outside the library")
- `src/substrate/conformance/__init__.py`
- `src/substrate/conformance/performance.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The reference topology and the way the rate is measured do not change.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/conformance/__init__.py`
- `src/substrate/conformance/performance.py`

### Steps

**1.** `src/substrate/conformance/__init__.py`, lines 3–4, the end of the file, old:

```python
"""The conformance suite (product §7) — the v1.0 release gate and its hardware-sensitive perf
floor."""
```

new:

```python
"""Exports the runner of the 17 release-gate checks and the types of its report."""

from .report import run_conformance
from .result import CheckResult, ConformanceReport, Status

__all__ = ["CheckResult", "ConformanceReport", "Status", "run_conformance"]
```

**2.** `src/substrate/conformance/performance.py`, lines 3–31, old:

```python
"""The N-PERF-1 reference-shape append-rate probe (product N-PERF-1; technical §18).

The reference shape (N-PERF-1): 50 registered Predicates and 10 Views, where subscription
filtering reduces SUBSTANTIVE evaluations to <=5 Predicates per append. We build exactly
that: 10 Views and 50 Triggers, but each Trigger subscribes to a NARROW kind so only a
handful match any given append (the subscription index is what makes the floor achievable —
F-PRED-1). A single Producer emits a large burst of events; we measure wall-clock append
throughput (events appended / elapsed) with NoFsync so the disk does not dominate the
kernel-cycle measurement the floor is about.

This is the LIGHTWEIGHT probe the conformance harness (check 15) calls for a quick honest
floor read. The dedicated pytest-benchmark gate (test_performance.py) is the regression-vs-previous-
release-tag mechanism; both measure the same shape. Numbers are REAL — never fudged; if the
floor is not met on the host, the caller reports the measured rate and FAILS honestly.

SPEC-CONFIRM (review #5): the probe measures at the SUBSCRIPTION-FILTERED shape — <=5
substantive Predicate evaluations per append, not all 50. That is EXACTLY N-PERF-1's defined
shape: the requirement explicitly states that subscription filtering (F-PRED-1) reduces
substantive evaluations to <=5 per append, and that filtering "is what makes N-PERF-1's
stated shape achievable" (product §6). So the throughput floor — 40,000 appends/sec (product
amendment A2; revised down from the original 100K once the RFC-8785 canonical encode, which
dominates per-append cost, was in place) — is defined AGAINST the filtered shape, not "with all
50 predicates evaluating every append." The probe is at the right shape; do not read the floor as
the unfiltered worst case.
"""

# NOTE: This comment style above is insane. Very hard to read. Its hard to tell what is in here...
# conformance to what? is this the right place for these files?
from __future__ import annotations
```

new:

```python
"""Measures how many events per second a run of the reference topology appends, for check 15."""

from __future__ import annotations
```

**3.** `src/substrate/conformance/performance.py`, line 40, old:

```python
from substrate._support.kinds import PRODUCER_COMPLETED
```

new:

```python
from substrate.event.kinds import PRODUCER_COMPLETED
```

**4.** `src/substrate/conformance/performance.py`, lines 48–52, old:

```python
from ..trigger import Trigger
from .._support.contracts import ViewShape
from ..view.definition import View
from .._support.names import ViewName
from ..record.record_writer import NoFsync
```

new:

```python
from ..trigger import Trigger
from ..view.definition import View, ViewName, ViewShape
from ..record.record_writer import NoFsync
```

### Content assertions

- `grep -qxF '__all__ = ["CheckResult", "ConformanceReport", "Status", "run_conformance"]' src/substrate/conformance/__init__.py`
- `grep -qx 'from ..view.definition import View, ViewName, ViewShape' src/substrate/conformance/performance.py`
- `sh -c '! grep -nE "_support|NOTE:" src/substrate/conformance/performance.py'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/conformance/__init__.py src/substrate/conformance/performance.py`
- `RUN ruff format --check src/substrate/conformance/__init__.py src/substrate/conformance/performance.py`
- `RUN ruff check --config ruff-form.toml src/substrate/conformance/__init__.py src/substrate/conformance/performance.py`
- `RUN mypy src/substrate/conformance/__init__.py src/substrate/conformance/performance.py`
- `RUN pytest tests/test_structure.py --runxfail -k "conformance/__init__.py or conformance/performance.py"`
- `RUN pytest tests/conformance`

## done criteria

`substrate.conformance` states its public names, and both modules meet the form.

## notes

- `tests/conformance/test_performance.py` skips unless `SUBSTRATE_PERF_GATE=1`, as it does today; `test_perf_check_reports_a_real_measured_rate` in `tests/conformance/test_conformance.py` runs `performance.py`.
- The `NOTE` comment goes because the plan gives it to pass 1 alone (comment 15), and this card carries it out.
- `__all__` holds the runner that `cli/conformance.py` calls and the three types its report is made of.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
