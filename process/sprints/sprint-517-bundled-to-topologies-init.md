# Sprint 517 — move `bundled.py`'s content into `topologies/__init__.py` (stage 12, Contents of topologies/, 4 of 5)

```yaml
---
id: 517
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization, Contents of topologies/)
pass_kind: architecture
depends_on: [516]
plan: SEQUENCE :247; design r4 §"Contents of `topologies/`" (`bundled.py` → `topologies/__init__.py`)
cross_repo: substrate only
---
```

## Context the builder reads first

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. `process/WORKING_AGREEMENT.md`.

## Scope

The registry of bundled topologies lives in `src/substrate/topologies/bundled.py` (237 lines; exports `BUNDLED`, `register_all`, `names`, `record_path`, plus 7 private factories `_code_review`, `_pair_coding`, `_recursive`, `_fanout_review_ci`, `_best_of_n_verified_ci`, `_research_sweep_ci`, `_daily_ci`, `_has_answer_six`). Design r4 says this registry belongs in `topologies/__init__.py`. Today's `topologies/__init__.py` holds only a 14-line docstring.

**Move the content** of `bundled.py` into `src/substrate/topologies/__init__.py`:

1. Read `bundled.py` IN FULL.
2. Read `topologies/__init__.py` IN FULL.
3. Rewrite `topologies/__init__.py` to hold both docstrings merged (keep the current 14-line prose, add bundled's module docstring below it), followed by every import, constant, function and public name from `bundled.py` in the same order. Preserve `__all__` (if present) and SPDX header exactly once at the top. Every public name (`BUNDLED`, `register_all`, `names`, `record_path`) is reachable as `substrate.topologies.names()` etc. The private factories (`_code_review`, …) remain private module attributes of `topologies`.
4. Rewrite `src/substrate/topologies/bundled.py` to a one-line re-export shim that preserves every existing `from substrate.topologies.bundled import X` or `from substrate.topologies import bundled` consumer. Shape:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Compatibility shim. The bundled-topology registry now lives at `substrate.topologies`
(sprint 517, stage 12). This module re-exports its public and private surface so existing
`from substrate.topologies.bundled import X` and `from substrate.topologies import bundled`
consumers keep working; new code uses `substrate.topologies` directly."""

from . import (  # noqa: F401
    BUNDLED,
    _best_of_n_verified_ci,
    _code_review,
    _daily_ci,
    _fanout_review_ci,
    _has_answer_six,
    _pair_coding,
    _recursive,
    _research_sweep_ci,
    names,
    record_path,
    register_all,
)
```

Match the actual private-name set from `bundled.py`'s content — read it in full before you write the shim. Do NOT include any name not present in `bundled.py`.

Hard rule 12 (no deletions): the shim keeps `bundled.py` on disk as a re-export; nothing is removed.

**DO NOT TOUCH:**
- Importers of `substrate.topologies.bundled` — they continue to work through the shim without edit. The 15 test files that import `from substrate.topologies import bundled` or `from substrate.topologies.bundled import …` STAY unchanged.
- The `pyproject.toml` layers contract's `ignore_imports` entry `substrate.topologies.tool_loop.substrate_tools -> substrate.topologies.bundled` — the shim preserves the path. STAYS.
- `../substrate-ui/` — live-grep to confirm no substrate-ui file depends on the physical bundled.py path.

## Invariant

After your changes:
- `topologies/__init__.py` contains every public and private name from `bundled.py` (grep for each name: `BUNDLED`, `register_all`, `names`, `record_path`, `_code_review`, `_pair_coding`, `_recursive`, `_fanout_review_ci`, `_best_of_n_verified_ci`, `_research_sweep_ci`, `_daily_ci`, `_has_answer_six`).
- `bundled.py` exists and re-exports the same names from `. (topologies)`.
- `python -c "from substrate.topologies import BUNDLED, names, record_path; from substrate.topologies.bundled import BUNDLED as B2, names as n2; assert BUNDLED is B2 and names is n2; print('bundled ok', len(BUNDLED), names()[:3])"` prints `bundled ok ...`.
- `lint-imports` passes with `Contracts: 3 kept, 0 broken.`.
- Every record on disk byte-identical.

## Command exit codes (all 0, set `PYTHONPATH="$PWD/src"`)

- `python -c "from substrate.topologies import BUNDLED, names, record_path; from substrate.topologies.bundled import BUNDLED as B2, names as n2; assert BUNDLED is B2 and names is n2; print('bundled ok', len(BUNDLED))"`.
- `python -m pytest tests/test_bundled_swebench_repair.py tests/test_join_rest_of_fanin_450.py tests/test_best_of_n_verified_declared_380.py tests/test_golden_master_18_360.py tests/test_tool_loop_declared_387.py tests/test_code_review_declared_379.py tests/test_session_topology_bundled.py tests/test_record_comparator_359.py tests/test_substrate_tools_inspect_record_227.py tests/test_swebench_repair_declared_384.py tests/test_bundled_app_factories_224b.py tests/test_tool_args_substrate_tools_436.py tests/test_session_declared_389.py -q`.
- `python -m pytest -m "not realmodel" -q` — 0 failures.
- `substrate conformance --no-perf` — 15/0/1/1.
- `python -m mypy` — 0 errors.
- `lint-imports` — 3 kept, 0 broken.
- `ruff check .` and `ruff format --check .` — clean.

## Done

Every public and private name from `bundled.py` is reachable as `substrate.topologies.X`; the shim at `bundled.py` keeps the old import path working byte-identically; no consumer edited; all gates green.

## Notes

- Commit exactly once with message `topologies: lift bundled registry into __init__.py; keep bundled.py as a re-export shim (sprint 517, Contents of topologies/)`. No attribution footer. Do NOT push.
- Your `idle_notification` is a HARD return. Commit before returning; run every gate to exit 0 before returning; never report "running in background" and yield — read the log before returning.
- Hard rule 12 reasoning is in the Scope section. Do NOT `git rm bundled.py`.

## Supervisor report shape

One paragraph: commit SHA; the `bundled ok ...` one-liner output; the gate tally; identity check (`BUNDLED is substrate.topologies.bundled.BUNDLED`); any file touched beyond `__init__.py` and `bundled.py`.
