---
id: 014
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 014 — the record scripts find the examples by their folders

## scope

`scripts/gen_topology_records.py` and `scripts/diff_regenerated_records.py` read the runs of every `examples/*/ci_configuration.py` beside the old configurations. A source of records is now a folder and the runs that fill it, so a run may pause and be resumed and may hold another's record. Both scripts take the names of the topologies to run.

## prerequisites

- none; `examples/` need not exist for the scripts to run

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `process/planning/2026-12-16-refactor-direction/pass-4/CHUNKS.md`, "shared"
- `scripts/gen_topology_records.py`
- `scripts/diff_regenerated_records.py`
- `src/substrate/examples/ci_configurations.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- With no name given, the old topologies run as they did, into the same places.
- No committed record changes.

## artifact contract

### Files created

- none

### Files modified

- `scripts/gen_topology_records.py`
- `scripts/diff_regenerated_records.py`

### Edits

Line numbers are those of the files at `9e291616`.

**`scripts/gen_topology_records.py`**, lines 3–54, the rest of the file. Old:

```python
"""Regenerates the committed CI-mode run records of the topologies that have a CI configuration.

Usage:
    uv run python scripts/gen_topology_records.py

It takes no arguments. It runs each topology from its CI configuration and replaces the record
beside its code, the swebench_repair record under research/swebench/solver/records included. The
wall-clock `t`, the run id and the instance ids differ on each run; the event sequence is stable.
"""

from __future__ import annotations

import asyncio
import shutil
import sys
from collections.abc import Callable
from pathlib import Path

from substrate import Runtime, Topology

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

SWEBENCH_REPAIR_RECORD = REPO / "research" / "swebench" / "solver" / "records" / "ci_mode.record"


def record_sources() -> dict[str, tuple[Callable[[], Topology], Path]]:
    from substrate.examples.ci_configurations import CI_CONFIGURATIONS, record_path
    from research.swebench.solver.ci_configuration import swebench_repair_ci
    from substrate.topologies.code_review.ci_configuration import RECORD, ci_configuration

    sources = {name: (factory, record_path(name)) for name, factory in CI_CONFIGURATIONS.items()}
    sources["code_review"] = (ci_configuration, RECORD)
    sources["swebench_repair"] = (swebench_repair_ci, SWEBENCH_REPAIR_RECORD)
    return dict(sorted(sources.items()))


async def main() -> None:
    sources = record_sources()
    for factory, root in sources.values():
        if root.exists():
            shutil.rmtree(root)
        root.parent.mkdir(parents=True, exist_ok=True)
        await Runtime(root).run(factory())
    for root in {root.parent.parent for _, root in sources.values()}:
        for lock in root.rglob(".lock"):
            lock.unlink()
    print(f"wrote CI-mode records for {len(sources)} topologies beside their code")


if __name__ == "__main__":
    asyncio.run(main())
```

New:

```python
"""Regenerates the committed CI-mode run records of the topologies that have a CI configuration.

Usage:
    uv run python scripts/gen_topology_records.py [NAME ...]

NAME is a topology: `examples.debate` is the one in the folder `examples/debate/`, and `debate`,
without the prefix, the one in `substrate.examples`. The others are `code_review` and
`swebench_repair`. With no NAME all are run. Each run starts from the topology's CI configuration,
and the new records take the place of those in its `records/` folder. The wall-clock `t`, the run
id and the instance ids differ on each run; the event sequence is stable.
"""

from __future__ import annotations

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

SWEBENCH_REPAIR_RECORD = REPO / "research" / "swebench" / "solver" / "records" / "ci_mode.record"

RecordedRun = Callable[[Path], Awaitable[RunResult]]


class RecordSource:
    def __init__(self, folder: Path, runs: Mapping[str, RecordedRun]) -> None:
        self.folder = folder
        self._runs = runs

    async def write(self, folder: Path) -> None:
        for configuration, run in self._runs.items():
            await run(folder / f"{configuration}.record")
        for lock in folder.rglob(".lock"):
            lock.unlink()

    async def rewrite(self) -> None:
        for record in self.folder.glob("*.record"):
            shutil.rmtree(record)
        await self.write(self.folder)


def _topology_source(factory: Callable[[], Topology], record: Path) -> RecordSource:
    async def run(record_root: Path) -> RunResult:
        return await factory().run(record_root)

    return RecordSource(record.parent, {record.stem: run})


def example_sources(package: Path) -> dict[str, RecordSource]:
    sources = {}
    for path in sorted(package.glob("*/ci_configuration.py")):
        name = f"{package.name}.{path.parent.name}"
        configuration = import_module(f"{name}.ci_configuration")
        sources[name] = RecordSource(configuration.RECORDS, configuration.RUNS)
    return sources


def record_sources() -> dict[str, RecordSource]:
    from substrate.examples.ci_configurations import CI_CONFIGURATIONS, record_path
    from research.swebench.solver.ci_configuration import swebench_repair_ci
    from substrate.topologies.code_review.ci_configuration import RECORD, ci_configuration

    sources = {
        name: _topology_source(factory, record_path(name))
        for name, factory in CI_CONFIGURATIONS.items()
    }
    sources["code_review"] = _topology_source(ci_configuration, RECORD)
    sources["swebench_repair"] = _topology_source(swebench_repair_ci, SWEBENCH_REPAIR_RECORD)
    return dict(sorted(sources.items())) | example_sources(REPO / "examples")


def chosen_sources(names: Sequence[str]) -> dict[str, RecordSource]:
    sources = record_sources()
    unknown = sorted(set(names) - sources.keys())
    if unknown:
        raise SystemExit(f"no CI configuration is named {', '.join(unknown)}")
    return {name: sources[name] for name in names} if names else sources


async def main(names: Sequence[str]) -> None:
    sources = chosen_sources(names)
    for source in sources.values():
        await source.rewrite()
    print(f"wrote CI-mode records for {len(sources)} topologies beside their code")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*", metavar="NAME")
    asyncio.run(main(parser.parse_args().names))
```

**`scripts/diff_regenerated_records.py`**, lines 3–28, from the docstring to the first line of `_committed_copy`'s body. Old:

```python
"""Prove the committed CI-mode records are what their CI configurations still write.

Each record named by `scripts/gen_topology_records.py` is regenerated into a temporary folder and
compared with its committed form at `--base` (default `HEAD`, read through `git show`) by
`all_divergences`, which leaves out the run id, instance ULIDs, `t` and error reprs, as the golden
master does. A fresh run mints new ones, so the frame text and CRCs cannot be equal; the
comparator is the equivalence. The script exits 0 when no record diverges, 1 otherwise.

Usage: `.venv/bin/python scripts/diff_regenerated_records.py [--base REV]`.
"""

from __future__ import annotations

import argparse
import asyncio
import subprocess
import sys
import tempfile
from pathlib import Path

from gen_topology_records import REPO, record_sources
from substrate import Runtime, all_divergences


def _committed_copy(record: Path, base: str, into: Path) -> Path:
    relative = record.relative_to(REPO)
```

New:

```python
"""Prove the committed CI-mode records are what their CI configurations still write.

The records of each topology that `scripts/gen_topology_records.py` names are regenerated into a
temporary folder and compared with their committed form at `--base` (default `HEAD`, read through
`git show`) by `all_divergences`, which leaves out the run id, instance ULIDs, `t` and error reprs,
as the golden master does. A fresh run mints new ones, so the frame text and CRCs cannot be equal;
the comparator is the equivalence. The script exits 0 when no record diverges, 1 otherwise.

Usage: `uv run python scripts/diff_regenerated_records.py [--base REV] [NAME ...]`. With no NAME all
topologies are compared. `--base "$(git write-tree)"` reads the records that are staged.
"""

from __future__ import annotations

import argparse
import asyncio
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path

from gen_topology_records import REPO, RecordSource, chosen_sources
from substrate import all_divergences


def _committed_copy(folder: Path, base: str, into: Path) -> Path:
    relative = folder.relative_to(REPO)
```

**`scripts/diff_regenerated_records.py`**, lines 48–69, from `main` to the end of the file. Old:

```python
async def main(base: str) -> int:
    failed = 0
    sources = record_sources()
    with tempfile.TemporaryDirectory() as tmp:
        for name, (factory, record) in sources.items():
            committed = _committed_copy(record, base, Path(tmp) / "committed" / name)
            fresh = Path(tmp) / "fresh" / name
            await Runtime(fresh).run(factory())
            divergences = all_divergences(fresh, committed, {})
            print(
                f"{'FAIL' if divergences else 'ok  '} {name}"
                + "".join(f"\n      seq {d.seq}: {d.field}" for d in divergences[:5])
            )
            failed += bool(divergences)
    print(f"{len(sources) - failed} of {len(sources)} records match their committed form")
    return 1 if failed else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="HEAD")
    sys.exit(asyncio.run(main(parser.parse_args().base)))
```

New:

```python
def _record_differences(fresh: Path, committed: Path) -> list[str]:
    if not fresh.exists():
        return [f"{fresh.name}: committed, but no run writes it"]
    if not committed.exists():
        return [f"{fresh.name}: written by a run, but not committed"]
    return [
        f"{fresh.name} seq {difference.seq}: {difference.field}"
        for difference in all_divergences(fresh, committed)
    ]


async def _source_differences(source: RecordSource, base: str, into: Path) -> list[str]:
    committed = _committed_copy(source.folder, base, into / "committed")
    fresh = into / "fresh"
    await source.write(fresh)
    names = {record.name for folder in (fresh, committed) for record in folder.glob("*.record")}
    return [
        line
        for name in sorted(names)
        for line in _record_differences(fresh / name, committed / name)
    ]


async def main(base: str, names: Sequence[str]) -> int:
    failed = 0
    sources = chosen_sources(names)
    with tempfile.TemporaryDirectory() as tmp:
        for name, source in sources.items():
            differences = await _source_differences(source, base, Path(tmp) / name)
            print(
                f"{'FAIL' if differences else 'ok  '} {name}"
                + "".join(f"\n      {line}" for line in differences[:5])
            )
            failed += bool(differences)
    print(f"{len(sources) - failed} of {len(sources)} topologies match their committed records")
    return 1 if failed else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="HEAD")
    parser.add_argument("names", nargs="*", metavar="NAME")
    arguments = parser.parse_args()
    sys.exit(asyncio.run(main(arguments.base, arguments.names)))
```

### Content assertions

- `sh -c '! grep -nE "\bRuntime\b" scripts/gen_topology_records.py scripts/diff_regenerated_records.py'`
- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py debate | grep -q "1 of 1 topologies match"'`
- `sh -c '! uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py nonesuch'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/gen_topology_records.py scripts/diff_regenerated_records.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/gen_topology_records.py scripts/diff_regenerated_records.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" game_of_life` returns 0

## observation contract

None for the records, which do not change. Card 015 observes the new kinds of run.

## rules

- 11: the scripts know one thing of an example, its `RECORDS` and `RUNS`; how a run goes is the example's.
- 12: `all_divergences` still compares; `Topology.run` takes the place of the deprecated `Runtime(root).run(topology)`.
- 14: `write` fills a folder, and `rewrite` clears the committed one first.
- 15: `RecordSource` joins a folder with the runs that fill it, and is complete once constructed.

## done criteria

The second script passes over every topology that has a committed record today, and either script takes one name.

## notes

The new examples are named `examples.<name>` and the old ones `<name>`, so the two of one name are kept apart until the closing group removes the old.

The records are found by their folder, not listed: a run that holds another's record writes it beside its own, and the second script compares each record that either side has. So a record nobody writes, or one nobody committed, is a failure.

The second script runs whole here because the card changes what it does for every topology. At `9e291616` it passed all 12 records in 0.6 seconds, for the models are stand-ins.

`git write-tree` prints the id of a tree made from the index. Both git commands of `_committed_copy` take it in the place of a revision, so a card that writes a new record can prove it before it is committed.

The imports inside `record_sources` stay there: `sys.path` must be set first, and `scripts/**` has `PLC0415` off for that reason.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.
