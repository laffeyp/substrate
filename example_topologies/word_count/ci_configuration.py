# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The run of the word count that has a committed record, and the folder of the record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from substrate import RunResult
from substrate.topology.runtime import RunOptions

from .topology import Document, WordCount

RECORDS = Path(__file__).parent / "records"

DOCUMENTS = (
    Document(name="jump", text="The quick brown fox jumps over the lazy dog."),
    Document(name="wake", text="The dog wakes. The fox is quick, and the dog is not."),
    Document(name="rest", text="A fox rests, a dog rests."),
)


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await WordCount(DOCUMENTS, partitions=2).run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
