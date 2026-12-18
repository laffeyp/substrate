# Sprint 353 — finish `tests/examples/test_topology_pressure.py`

---
id: 353
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/examples/test_topology_pressure.py` imports `EXIT_OK` from `substrate.cli.utils` and opens with one sentence saying what it tests, with no decision number.

## prerequisites

- The `cli-tools` card (101–140) that creates `src/substrate/cli/utils.py` from `src/substrate/cli/_common.py`.

## context_files

- `tests/examples/test_topology_pressure.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/examples/test_topology_pressure.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/test_topology_pressure.py`

### Edits

Lines 3–11, old:

```python
"""Pressure + end-to-end tests for the CI configurations of the examples.

Beyond the happy-path structural tests, this exercises: the CLI end-to-end over the committed
records (CliRunner, real exit codes); determinism (two independent runs are D-8 log-equivalent
via first_divergence); LIVENESS (a topology finalises under reviewer FAILURES even when the
quorum is unreachable — all_completed finalises on every Producer ending, see the corrected
per-test note); and the negative paths (a failing model, boundary quorums, single / deep /
high-fanout shapes, runaway recursion at the shallowest depth).
"""
```

New:

```python
"""Tests the CI configurations end to end: the CLI, determinism, failures and edge shapes."""
```

Line 22, old:

```python
from substrate.cli._common import EXIT_OK
```

New:

```python
from substrate.cli.utils import EXIT_OK
```

### Content assertions

- `grep -qxF '"""Tests the CI configurations end to end: the CLI, determinism, failures and edge shapes."""' tests/examples/test_topology_pressure.py` returns 0
- `grep -qxF 'from substrate.cli.utils import EXIT_OK' tests/examples/test_topology_pressure.py` returns 0
- `sh -c '! grep -q "_common" tests/examples/test_topology_pressure.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_topology_pressure.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_topology_pressure.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/examples/test_topology_pressure.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_topology_pressure.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file imports from `substrate.cli.utils`, opens with its sentence, and its tests pass.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
