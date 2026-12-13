# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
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
