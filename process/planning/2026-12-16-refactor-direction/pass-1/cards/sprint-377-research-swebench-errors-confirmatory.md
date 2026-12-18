# Sprint 377 — finish `swebench/errors.py` and `swebench/confirmatory.py`

```yaml
---
id: 377
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstring of `research/swebench/errors.py` with one plain sentence. Give `research/swebench/confirmatory.py`, which has no module docstring, one, and make it import `ProviderRateLimited` from its home, `substrate.models.exceptions`. Nothing else in either file changes.

## prerequisites

- 171, which creates `src/substrate/models/exceptions.py`
- 173, which moves `ProviderRateLimited` there from `src/substrate/models/rate_limit.py`; before it, the new import fails

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/swebench/errors.py`
- `research/swebench/confirmatory.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the module docstring changes in `errors.py`. In `confirmatory.py` only the docstring and the one import change; every other name and statement stays.
- `classify_cell_error` still gives the reason `REASON_RATE_LIMITED` for a `ProviderRateLimited` raised by `substrate.models.rate_limit`.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/errors.py`
- `research/swebench/confirmatory.py`

### Change 1: `research/swebench/errors.py`, lines 3–15

Old:

```python
"""Typed exception hierarchy for the SWE-bench runner (F4, holistic review 2026-08-10).

Substrate ships its own exception hierarchy at `src/substrate/errors.py` for record + runtime
errors (`SubstrateError`, `BusLockedError`, `ProducerNotFound`, etc.); SWE-bench needs a
separate set for the boundary between the assay and the outside world (Docker, git, the
official harness). String-matching `repr(exc)` for `"docker"` / `"container"` / `"git"` is the
exact drift pattern Substrate's own typed hierarchy exists to eliminate.

Every exception here IS-A `SwebenchRunnerError`, itself a `RuntimeError` so an existing
broad handler keeps working. New code catches by type. `reason` is the shared closed-set
string from `_HARNESS_REASONS` at `assay/swebench.py`, so the runner's typed row and the
oracle's `Verdict.NO_VERDICT` reason field carry the SAME wire form — one lexicon across the
whole boundary (H-3 ratified 2026-08-10)."""
```

New:

```python
"""Exception types for Docker, git and harness failures, each with the reason a report gives."""
```

### Change 2: `research/swebench/confirmatory.py`, lines 1–4

Old:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations
```

New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Helpers of the confirmatory SWE-bench run: error reasons, cell rows, arm sets, model checks."""

from __future__ import annotations
```

### Change 3: `research/swebench/confirmatory.py`, lines 31–31

The line number is the file's before change 2.

Old:

```python
from substrate.models.rate_limit import ProviderRateLimited, SemaphorePool
```

New:

```python
from substrate.models.exceptions import ProviderRateLimited
from substrate.models.rate_limit import SemaphorePool
```

### Content assertions

- `grep -Fxq 'from substrate.models.exceptions import ProviderRateLimited' research/swebench/confirmatory.py`
- `grep -Fxq 'from substrate.models.rate_limit import SemaphorePool' research/swebench/confirmatory.py`
- `grep -Fxq '"""Exception types for Docker, git and harness failures, each with the reason a report gives."""' research/swebench/errors.py`
- `grep -Fxq '"""Helpers of the confirmatory SWE-bench run: error reasons, cell rows, arm sets, model checks."""' research/swebench/confirmatory.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/errors.py research/swebench/confirmatory.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/errors.py research/swebench/confirmatory.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/swebench/errors.py research/swebench/confirmatory.py`
- `uv run --locked --extra dev --python 3.12 python -c "from research.swebench.confirmatory import classify_cell_error; from substrate.models.rate_limit import ProviderRateLimited; assert classify_cell_error(ProviderRateLimited('k', 1)) == ('rate_limited', False)"`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_confirmatory_runner_exception_scope.py research/tests/swebench/test_log_projection_oracle_producer_failed.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the one sentence above, `confirmatory.py` takes `ProviderRateLimited` from `substrate.models.exceptions`, and every command returns 0.

## notes

`confirmatory.py` fails ruff `D100` today. The old text of `errors.py` names `src/substrate/errors.py` and `assay/swebench.py`, which do not exist. The module keeps its name: the form's target tree covers `src/substrate` only.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
