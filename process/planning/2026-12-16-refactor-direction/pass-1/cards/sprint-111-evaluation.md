# Sprint 111 — The `evaluation` package states its names

---
id: 111
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/evaluation/__init__.py` and `src/substrate/evaluation/assay_format.py`: each opens with one plain sentence, and the package face imports its public names and lists them in `__all__`. Verifiable property: both modules pass the structure test and the form lint.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` ("Package faces")
- `src/substrate/evaluation/__init__.py`
- `src/substrate/evaluation/assay_format.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The `NOTE` comment in `evaluation/__init__.py` stays: its second question, the package's name and place, belongs to pass 5.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/evaluation/__init__.py`
- `src/substrate/evaluation/assay_format.py`

### Steps

**1.** `src/substrate/evaluation/__init__.py`, lines 2–5, the end of the file, old:

```python
# Copyright (C) 2026 Peter Laffey

# NOTE: Why are there so many empty inits? what rules are we breaking? Then why is this called
# evaluation, what could it be called that is better.
```

new:

```python
# Copyright (C) 2026 Peter Laffey
"""Exports the file formats, verdicts and failure reasons the research assays share."""

# NOTE: Why are there so many empty inits? what rules are we breaking? Then why is this called
# evaluation, what could it be called that is better.
from .assay_format import (
    CODING_ASSAY_KIND,
    REASON_CONTAINER_CRASHED,
    REASON_DOCKER_ERROR,
    REASON_FIREWALL_VIOLATION,
    REASON_GIT_ERROR,
    REASON_HARNESS_ERROR,
    REASON_RATE_LIMITED,
    REASON_TIMED_OUT,
    SWEBENCH_ASSAY_KIND,
    CellSource,
    ReportFile,
    Verdict,
    classify_reason_string,
    provenance_status,
    read_cases_sidecar,
    read_meta,
    read_report,
    read_rows,
    report_path,
    write_report,
)

__all__ = [
    "CODING_ASSAY_KIND",
    "REASON_CONTAINER_CRASHED",
    "REASON_DOCKER_ERROR",
    "REASON_FIREWALL_VIOLATION",
    "REASON_GIT_ERROR",
    "REASON_HARNESS_ERROR",
    "REASON_RATE_LIMITED",
    "REASON_TIMED_OUT",
    "SWEBENCH_ASSAY_KIND",
    "CellSource",
    "ReportFile",
    "Verdict",
    "classify_reason_string",
    "provenance_status",
    "read_cases_sidecar",
    "read_meta",
    "read_report",
    "read_rows",
    "report_path",
    "write_report",
]
```

**2.** `src/substrate/evaluation/assay_format.py`, lines 2–3, old:

```python
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

new:

```python
# Copyright (C) 2026 Peter Laffey
"""Defines the assays' verdicts and failure reasons, and reads and writes their result files."""

from __future__ import annotations
```

### Content assertions

- `grep -q '^from .assay_format import ($' src/substrate/evaluation/__init__.py`
- `grep -q '^__all__ = \[$' src/substrate/evaluation/__init__.py`
- `grep -q '^# NOTE: Why are there so many empty inits' src/substrate/evaluation/__init__.py`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/evaluation/__init__.py src/substrate/evaluation/assay_format.py`
- `RUN ruff format --check src/substrate/evaluation/__init__.py src/substrate/evaluation/assay_format.py`
- `RUN ruff check --config ruff-form.toml src/substrate/evaluation/__init__.py src/substrate/evaluation/assay_format.py`
- `RUN mypy src/substrate/evaluation/__init__.py src/substrate/evaluation/assay_format.py`
- `RUN pytest tests/test_structure.py --runxfail -k "evaluation/__init__.py or evaluation/assay_format.py"`
- `RUN pytest research/tests/assay/test_assay_cells.py research/tests/swebench/test_assay_swebench.py`

## done criteria

`substrate.evaluation` states its public names, and both modules meet the form.

## notes

- `__all__` holds the 20 names that `research/` and substrate-ui import from `assay_format`. `REPORT_FILE_NAME`, which only `assay_format.py` reads, is left out.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
