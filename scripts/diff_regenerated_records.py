# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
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
    listing = subprocess.run(
        ["git", "ls-tree", "-r", "--name-only", base, "--", str(relative)],
        cwd=REPO,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split()
    if not listing:
        raise SystemExit(f"{relative}: not present at {base}")
    for name in listing:
        data = subprocess.run(
            ["git", "show", f"{base}:{name}"], cwd=REPO, check=True, capture_output=True
        ).stdout
        target = into / Path(name).relative_to(relative)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    return into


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
