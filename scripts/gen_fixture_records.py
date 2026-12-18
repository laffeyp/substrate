# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Write the committed records of the record tests' own topologies.

Regenerate with `uv run python scripts/gen_fixture_records.py`. The wall-clock `t`, the run id and
the instance ids differ on each run; the event sequence is stable.
"""

import asyncio
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from substrate.runtime.execution import Runtime  # noqa: E402
from tests.record.record_topologies import RECORDS_DIRECTORY, TOPOLOGIES, committed_record  # noqa: E402


async def main() -> None:
    RECORDS_DIRECTORY.mkdir(parents=True, exist_ok=True)
    for name, topology in TOPOLOGIES.items():
        root = committed_record(name)
        if root.exists():
            shutil.rmtree(root)
        await Runtime(root).run(topology())
    for lock in RECORDS_DIRECTORY.rglob(".lock"):
        lock.unlink()
    print(f"wrote {len(TOPOLOGIES)} records under {RECORDS_DIRECTORY}")


if __name__ == "__main__":
    asyncio.run(main())
