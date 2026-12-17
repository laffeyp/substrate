# Sprint 064 — `conformance/performance.py` and `conformance/record_checks.py` import from the new places

```yaml
---
id: 064
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the six imports in `src/substrate/conformance/performance.py` and the four in `src/substrate/conformance/record_checks.py` that name `substrate._support` or an inner module of the `producer` and `view` packages, so each names the module that holds the thing when pass 1 ends: `substrate.event`, `substrate.exceptions`, `substrate.names`, `substrate.producer`, `substrate.view`. The property to check: neither file contains `_support`, `producer.definition`, `view.definition` or `view.standard`.

## prerequisites

- 001 (`substrate.exceptions`), 002 (the kind vocabulary in `substrate.event`), 004 (`substrate.names`)
- 046 (`View` and `ViewShape` in `substrate.view`), 047 (`KindCount` in `substrate.view`), 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/conformance/performance.py` (120 lines)
- `src/substrate/conformance/record_checks.py` (234 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: six in `performance.py`, four in `record_checks.py`. No import is merged with another and none moves.
- NOTE 15 in `performance.py`, the two comment lines at lines 29–30 from `# NOTE: This comment style above is insane.` to `# conformance to what? is this the right place for these files?`, stays word for word where it is, with `from __future__ import annotations` directly under it. The docstring above it (lines 3–27) is not touched.
- An absolute import stays absolute and a relative one stays relative.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/conformance/performance.py`
- `src/substrate/conformance/record_checks.py`

### Steps

1. In `src/substrate/conformance/performance.py`, change lines 40, 45, 47, 49, 50 and 51. Lines 41–44, 46, 48 and 52 stay.

   Old line 40, new line 40:

```python
from substrate._support.kinds import PRODUCER_COMPLETED
```
```python
from substrate.event import PRODUCER_COMPLETED
```

   Old line 45, new line 45:

```python
from substrate.view.standard import KindCount
```
```python
from substrate.view import KindCount
```

   Old line 47, new line 47:

```python
from ..producer.definition import Producer
```
```python
from ..producer import Producer
```

   Old lines 49–51, new lines 49–51:

```python
from .._support.contracts import ViewShape
from ..view.definition import View
from .._support.names import ViewName
```
```python
from ..view import ViewShape
from ..view import View
from ..names import ViewName
```

2. In `src/substrate/conformance/record_checks.py`, change lines 11, 12, 15 and 20.

   Old lines 11–12, new lines 11–12:

```python
from .._support.kinds import INPUT_BUILD_FAILED, PRODUCER_COMPLETED, PRODUCER_STARTED
from ..producer.definition import Producer
```
```python
from ..event import INPUT_BUILD_FAILED, PRODUCER_COMPLETED, PRODUCER_STARTED
from ..producer import Producer
```

   Old line 15, new line 15:

```python
from .._support.errors import BusLockedError, ProducerNotFound
```
```python
from ..exceptions import BusLockedError, ProducerNotFound
```

   Old line 20, new line 20:

```python
from ..view.standard import KindCount
```
```python
from ..view import KindCount
```

### Content assertions

- `sh -c "! grep -qE '_support|producer\.definition|view\.definition|view\.standard' src/substrate/conformance/performance.py src/substrate/conformance/record_checks.py"` returns 0.
- `grep -c '^from substrate.event import PRODUCER_COMPLETED$' src/substrate/conformance/performance.py` prints `1`.
- `grep -c '^from substrate.view import KindCount$' src/substrate/conformance/performance.py` prints `1`.
- `grep -c '^from ..view import' src/substrate/conformance/performance.py` prints `2`.
- `grep -c '^from ..producer import Producer$' src/substrate/conformance/performance.py` prints `1`.
- `grep -c '^from ..names import ViewName$' src/substrate/conformance/performance.py` prints `1`.
- `grep -c '^# NOTE: This comment style above is insane.' src/substrate/conformance/performance.py` prints `1`.
- `grep -c '^# conformance to what? is this the right place for these files?$' src/substrate/conformance/performance.py` prints `1`.
- `grep -c '^from ..exceptions import BusLockedError, ProducerNotFound$' src/substrate/conformance/record_checks.py` prints `1`.
- `grep -c '^from ..view import KindCount$' src/substrate/conformance/record_checks.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.view as v, substrate.exceptions as x, substrate.conformance.performance as p, substrate.conformance.record_checks as r; assert p.ViewShape is v.ViewShape and p.View is substrate.View and p.KindCount is substrate.KindCount is r.KindCount and p.Producer is substrate.Producer is r.Producer and p.ViewName is substrate.ViewName and r.BusLockedError is x.BusLockedError"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/conformance/test_conformance.py tests/conformance/test_performance.py -q`
- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf`

## observation contract

- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf` returns 0 with no check failed; at `2f3fb7fc` its summary reads 15 passed, 0 failed, 1 deferred, 1 skipped (inventory, the state of the gates). Checks 10 to 17 run from `record_checks.py`.
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

Neither file names `_support` or an inner module of `producer` or `view`, NOTE 15 is unchanged, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `performance.py` ends with three one-line imports from the `view` package, one absolute and two relative. They are left as three statements so that each change is one line; the file already mixes both spellings.
- `ViewShape` is defined in `substrate.view` and is not in that package's `__all__` (deck, "Chunk 1b corrections"); it is importable all the same.
- `tests/conformance/test_performance.py` skips its floor gate unless `SUBSTRATE_PERF_GATE` is set and always runs `test_perf_probe_runs_and_reports_a_real_number`, which calls `measure_append_rate`; `--no-perf` skips check 15, so that test is what exercises `performance.py` here.
- `substrate.conformance` is the second layer of the import contract; every new import points below it.
- NOTE 15 is the Architect's comment on this file's docstring; the docstring is rewritten by the chunk 2 card that covers `conformance/`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
