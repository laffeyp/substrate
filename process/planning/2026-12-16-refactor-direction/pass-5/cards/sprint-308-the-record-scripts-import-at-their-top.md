---
id: 308
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 308 — the record scripts import at their top

## scope

`scripts/gen_topology_records.py` and `scripts/gen_fixture_records.py` import everything at their top, without changing `sys.path`, and the second lets each Topology run itself.

## prerequisites

- 161, 171 (change `gen_topology_records.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/gen_topology_records.py`, as card 171 leaves it
- `scripts/gen_fixture_records.py`
- `scripts/diff_regenerated_records.py`, which imports the first
- `tests/scripts/test_gen_topology_records.py`
- `pyproject.toml`, the wheel's `packages`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Both scripts write the same records at the same places, and the first takes the same names.
- `REPO`, `RecordSource`, `example_sources` and `chosen_sources` stay: `diff_regenerated_records.py` and the test import them.

## artifact contract

### Files created

- none

### Files modified

- `scripts/gen_topology_records.py`
- `scripts/gen_fixture_records.py`

### Edits

**`scripts/gen_topology_records.py`**. Old:

```python
import argparse
import asyncio
import shutil
import sys
from collections.abc import Awaitable, Callable, Mapping, Sequence
from importlib import import_module
from pathlib import Path

from substrate import RunResult, Topology

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

SWEBENCH_REPAIR_RECORD
```

New:

```python
import argparse
import asyncio
import shutil
from collections.abc import Awaitable, Callable, Mapping, Sequence
from importlib import import_module
from pathlib import Path

from research.swebench.solver.ci_configuration import swebench_repair_ci
from substrate import RunResult, Topology

REPO = Path(__file__).resolve().parent.parent
SWEBENCH_REPAIR_RECORD
```

Old:

```python
def record_sources() -> dict[str, RecordSource]:
    from research.swebench.solver.ci_configuration import swebench_repair_ci

    return {
```

New:

```python
def record_sources() -> dict[str, RecordSource]:
    return {
```

**`scripts/gen_fixture_records.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Writes the committed records of the record tests' own topologies.

Usage:
    uv run python scripts/gen_fixture_records.py

It takes no arguments. The wall-clock `t`, the run id and the instance ids differ on each run; the
event sequence is stable.
"""

import asyncio
import shutil

from tests.record.record_topologies import RECORDS_DIRECTORY, TOPOLOGIES, committed_record


async def main() -> None:
    RECORDS_DIRECTORY.mkdir(parents=True, exist_ok=True)
    for name, topology in TOPOLOGIES.items():
        root = committed_record(name)
        if root.exists():
            shutil.rmtree(root)
        await topology().run(root)
    for lock in RECORDS_DIRECTORY.rglob(".lock"):
        lock.unlink()
    print(f"wrote {len(TOPOLOGIES)} records under {RECORDS_DIRECTORY}")


if __name__ == "__main__":
    asyncio.run(main())
```

Last, the format: `uv run --locked --extra dev --python 3.12 ruff format scripts/gen_topology_records.py scripts/gen_fixture_records.py`.

### Content assertions

- `sh -c '! grep -nE "sys\.path|noqa|runtime\.execution" scripts/gen_topology_records.py scripts/gen_fixture_records.py'`
- Both find their imports when they are run by path from another folder:

```
sh -c 'R="$PWD"; cd / && for name in gen_topology_records gen_fixture_records; do "$R/.venv/bin/python" -c "import runpy, sys; runpy.run_path(sys.argv[1])" "$R/scripts/$name.py" || exit 1; done'
```

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py swebench_repair example_topologies.game_of_life` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/gen_topology_records.py scripts/gen_fixture_records.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,E722,BLE001,S110 scripts/gen_topology_records.py scripts/gen_fixture_records.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/gen_topology_records.py scripts/gen_fixture_records.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/scripts/test_gen_topology_records.py` returns 0

## observation contract

`diff_regenerated_records.py` writes two topologies' records again and compares them with the committed ones.

## rules

- 9: every import is at the top, and `PLC0415` and `E402` find nothing.
- 12: the Topology runs itself.

## done criteria

Neither script changes where Python looks for modules.

## notes

The repository's environment is an editable install. `example_topologies` stands at the root of the repository and is in the wheel's `packages`, so hatch puts that root on the path of the environment, and `research` and `tests` are found there from any folder. At `28afd394` `.venv/lib/python3.12/site-packages/_editable_impl_substrate_kernel.pth` holds two lines, the root and `src/`.

`gen_fixture_records.py` is not run here: it would write the committed records again, with new ids. The card imports it.

`example_sources` and `RecordSource` were read and break no rule, and so was `scripts/diff_regenerated_records.py`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
